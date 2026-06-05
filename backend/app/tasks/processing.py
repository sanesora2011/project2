"""异步处理任务——OCR识别 + AI管道，更新数据库状态。"""
import json
import asyncio
from uuid import UUID

from app.tasks.celery_app import celery_app
from app.database import async_session
from app.models.knowledge_item import KnowledgeItem
from app.models.category import Category
from app.models.tag import Tag
from app.services.ocr import ocr_service
from app.services.ai_pipeline import ai_pipeline
from app.services.file_storage import file_storage


async def _process_item(item_id: UUID) -> None:
    """执行完整的AI处理管道：OCR → AI分析 → 更新数据库。"""
    async with async_session() as db:
        # 1. 查找条目
        from sqlalchemy import select
        result = await db.execute(select(KnowledgeItem).where(KnowledgeItem.id == item_id))
        item = result.scalar_one_or_none()
        if not item:
            return

        try:
            # 更新状态为处理中
            item.status = "processing"
            await db.commit()

            # 2. 读取文件内容
            file_content = (file_storage.upload_dir / item.file_path).read_bytes()

            # 3. OCR 识别（仅对图片类型）
            ocr_text = ""
            ocr_json = None
            if item.file_type == "image":
                ocr_result = await ocr_service.recognize(file_content, item.file_path)
                ocr_text = ocr_result.get("text", "")
                ocr_json = json.dumps(ocr_result, ensure_ascii=False)

            # 4. AI 处理管道
            if ocr_text.strip():
                ai_result = await ai_pipeline.process(ocr_text)
            else:
                # 无文字内容使用默认值
                ai_result = {
                    "title": f"图片 ({item.file_path.split('/')[-1]})",
                    "category": "生活与其他",
                    "tags": [],
                    "summary": "",
                }

            # 5. 查找或创建分类
            category_name = ai_result.get("category", "生活与其他")
            cat_result = await db.execute(select(Category).where(Category.name == category_name))
            category = cat_result.scalar_one_or_none()
            if not category:
                category = Category(name=category_name, icon="📂")
                db.add(category)
                await db.flush()

            # 6. 查找或创建标签
            tag_objects = []
            for tag_name in ai_result.get("tags", []):
                tag_name = tag_name.strip()[:50]
                if not tag_name:
                    continue
                tag_result = await db.execute(select(Tag).where(Tag.name == tag_name))
                tag = tag_result.scalar_one_or_none()
                if not tag:
                    tag = Tag(name=tag_name)
                    db.add(tag)
                    await db.flush()
                tag.usage_count += 1
                tag_objects.append(tag)

            # 7. 更新知识条目
            item.title = ai_result.get("title", "未命名")
            item.content_text = ocr_text
            item.summary = ai_result.get("summary", "")
            item.ocr_raw = ocr_json
            item.category_id = category.id
            item.tags = tag_objects

            # 8. 生成向量嵌入并存入 Qdrant（用于语义搜索）
            if ocr_text.strip():
                try:
                    from app.services.embedding import embedding_service
                    from app.services.qdrant_service import qdrant_service

                    # 组合文本：标题 + 摘要 + OCR文本（语义搜索用）
                    search_text = f"{item.title} {item.summary} {ocr_text[:2000]}"
                    vector = await embedding_service.embed(search_text)
                    await qdrant_service.upsert(item.id, vector, {
                        "title": item.title,
                        "category": category_name,
                    })
                except Exception as embed_err:
                    # 嵌入失败不阻塞主流程，仅记录日志
                    print(f"[WARNING] 向量嵌入失败 (item={item_id}): {embed_err}")

            item.status = "ready"

            await db.commit()

        except Exception as e:
            # 处理失败，记录状态
            item.status = "failed"
            await db.commit()
            raise e


@celery_app.task(name="process_knowledge_item", bind=True)
def process_knowledge_item(self, item_id: str):
    """Celery 任务入口：处理知识条目。

    Args:
        item_id: 知识条目的 UUID 字符串
    """
    loop = asyncio.get_event_loop()
    loop.run_until_complete(_process_item(UUID(item_id)))
