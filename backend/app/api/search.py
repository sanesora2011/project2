"""搜索 API——PostgreSQL 全文搜索 + 关键词匹配。"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.knowledge_item import KnowledgeItem
from app.schemas.knowledge_item import KnowledgeItemResponse, KnowledgeItemListResponse

router = APIRouter(prefix="/api/search", tags=["搜索"])


@router.get("/", response_model=KnowledgeItemListResponse)
async def search(
    q: str = Query(..., min_length=1, description="搜索关键词"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """全文搜索知识条目。

    搜索范围：标题、OCR文本内容、AI摘要。
    使用 ILIKE 实现模糊匹配（后续阶段升级为 PostgreSQL tsvector 全文搜索）。
    """
    # 构建模糊搜索条件
    pattern = f"%{q}%"
    conditions = [
        KnowledgeItem.title.ilike(pattern),
        KnowledgeItem.content_text.ilike(pattern),
        KnowledgeItem.summary.ilike(pattern),
    ]

    # 基础查询（只查已就绪的条目）
    base_query = select(KnowledgeItem).options(
        selectinload(KnowledgeItem.category),
        selectinload(KnowledgeItem.tags),
    ).where(
        KnowledgeItem.status == "ready",
        or_(*conditions),
    ).order_by(KnowledgeItem.created_at.desc())

    # 总数
    count_query = select(func.count()).select_from(base_query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    # 分页
    offset = (page - 1) * page_size
    result = await db.execute(base_query.offset(offset).limit(page_size))
    items = result.scalars().all()

    return KnowledgeItemListResponse(
        items=[KnowledgeItemResponse.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )
