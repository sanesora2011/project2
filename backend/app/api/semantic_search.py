"""语义搜索 API——基于向量相似度的智能搜索。"""
from uuid import UUID
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.knowledge_item import KnowledgeItem
from app.services.embedding import embedding_service
from app.services.qdrant_service import qdrant_service
from app.schemas.knowledge_item import KnowledgeItemResponse

router = APIRouter(prefix="/api/semantic-search", tags=["语义搜索"])


@router.get("/", response_model=list[KnowledgeItemResponse])
async def semantic_search(
    q: str = Query(..., min_length=1, description="搜索内容（自然语言描述）"),
    limit: int = Query(10, ge=1, le=50, description="返回数量"),
    db: AsyncSession = Depends(get_db),
):
    """语义搜索——用自然语言描述你要找的内容。

    例如："怎么用Docker部署多个服务" 会找到相关的 Docker Compose 知识，
    即使知识条目中没有完全匹配的关键词。

    Args:
        q: 搜索查询（支持自然语言）
        limit: 返回数量
    """
    try:
        # 1. 将查询转为向量
        query_vector = await embedding_service.embed(q)

        # 2. 在 Qdrant 中语义搜索
        results = await qdrant_service.search(query_vector, limit=limit, score_threshold=0.5)

        if not results:
            return []

        # 3. 按相似度排序的 item_id 列表
        item_ids = [UUID(r["id"]) for r in results]
        score_map = {r["id"]: r["score"] for r in results}

        # 4. 从数据库加载知识条目（仅返回 ready 状态的）
        db_result = await db.execute(
            select(KnowledgeItem)
            .options(selectinload(KnowledgeItem.category), selectinload(KnowledgeItem.tags))
            .where(
                KnowledgeItem.id.in_(item_ids),
                KnowledgeItem.status == "ready",
            )
        )
        items = {str(item.id): item for item in db_result.scalars().all()}

        # 5. 按相似度排序返回
        sorted_items = []
        for item_id in item_ids:
            item = items.get(str(item_id))
            if item:
                sorted_items.append(KnowledgeItemResponse.model_validate(item))

        return sorted_items

    except Exception as e:
        # 语义搜索失败时返回空列表（不阻塞用户）
        print(f"[WARNING] 语义搜索失败: {e}")
        return []


@router.get("/related/{item_id}", response_model=list[KnowledgeItemResponse])
async def related_items(
    item_id: UUID,
    limit: int = Query(5, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
):
    """获取相关推荐——基于内容相似度。

    在查看某个知识条目时，推荐内容相似的其他条目。
    """
    try:
        # 获取原条目的内容
        result = await db.execute(
            select(KnowledgeItem).where(KnowledgeItem.id == item_id)
        )
        item = result.scalar_one_or_none()
        if not item:
            return []

        # 用条目的标题+摘要作为查询
        query_text = f"{item.title or ''} {item.summary or ''}"
        if not query_text.strip():
            return []

        query_vector = await embedding_service.embed(query_text)
        results = await qdrant_service.search(query_vector, limit=limit + 1, score_threshold=0.6)

        # 排除自己
        related_ids = [
            UUID(r["id"]) for r in results
            if UUID(r["id"]) != item_id
        ][:limit]

        if not related_ids:
            return []

        db_result = await db.execute(
            select(KnowledgeItem)
            .options(selectinload(KnowledgeItem.category), selectinload(KnowledgeItem.tags))
            .where(
                KnowledgeItem.id.in_(related_ids),
                KnowledgeItem.status == "ready",
            )
        )
        return [
            KnowledgeItemResponse.model_validate(item)
            for item in db_result.scalars().all()
        ]

    except Exception as e:
        print(f"[WARNING] 相关推荐失败: {e}")
        return []
