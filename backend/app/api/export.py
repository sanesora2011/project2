"""数据导出 API——支持导出为 Markdown 格式。"""
from uuid import UUID
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
import io
from datetime import datetime

from app.database import get_db
from app.models.knowledge_item import KnowledgeItem

router = APIRouter(prefix="/api/export", tags=["导出"])


@router.get("/markdown")
async def export_markdown(
    category_id: UUID | None = Query(None, description="按分类导出"),
    db: AsyncSession = Depends(get_db),
):
    """导出知识条目为 Markdown 文件。

    生成格式：
    # 知识库导出 (日期)

    ## 标题1
    标签：tag1, tag2
    分类：分类名
    来源：URL
    摘要：...
    OCR文本：...

    ---
    """
    query = select(KnowledgeItem).options(
        selectinload(KnowledgeItem.category),
        selectinload(KnowledgeItem.tags),
    ).where(KnowledgeItem.status == "ready")

    if category_id:
        query = query.where(KnowledgeItem.category_id == category_id)

    query = query.order_by(KnowledgeItem.created_at.desc())
    result = await db.execute(query)
    items = result.scalars().all()

    # 生成 Markdown
    buffer = io.StringIO()
    export_date = datetime.now().strftime("%Y年%m月%d日")
    buffer.write(f"# 知识库导出 — {export_date}\n\n")
    buffer.write(f"> 共 {len(items)} 条知识\n\n---\n\n")

    for item in items:
        buffer.write(f"## {item.title or '未命名'}\n\n")
        if item.tags:
            tags_str = ", ".join(t.name for t in item.tags)
            buffer.write(f"**标签：** {tags_str}\n\n")
        if item.category:
            buffer.write(f"**分类：** {item.category.icon} {item.category.name}\n\n")
        if item.source_url:
            buffer.write(f"**来源：** {item.source_url}\n\n")
        if item.summary:
            buffer.write(f"**AI摘要：** {item.summary}\n\n")
        if item.content_text:
            buffer.write(f"**内容：**\n\n{item.content_text}\n\n")
        buffer.write(f"*创建时间：{item.created_at.strftime('%Y-%m-%d %H:%M')}*\n\n")
        buffer.write("---\n\n")

    buffer.seek(0)
    filename = f"knowledge-base-export-{datetime.now().strftime('%Y%m%d')}.md"

    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
