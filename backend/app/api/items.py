"""知识条目 CRUD API——列表查询、详情、更新、删除。"""
from uuid import UUID
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.knowledge_item import KnowledgeItem
from app.models.tag import Tag
from app.schemas.knowledge_item import (
    KnowledgeItemResponse,
    KnowledgeItemListResponse,
    KnowledgeItemUpdate,
)

router = APIRouter(prefix="/api/items", tags=["知识条目"])


@router.get("/", response_model=KnowledgeItemListResponse)
async def list_items(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    category_id: UUID | None = Query(None, description="按分类筛选"),
    tag_id: UUID | None = Query(None, description="按标签筛选"),
    status: str | None = Query(None, description="按状态筛选：pending/processing/ready/failed"),
    db: AsyncSession = Depends(get_db),
):
    """获取知识条目列表，支持分类、标签、状态筛选和分页。"""
    # 构建基础查询
    query = select(KnowledgeItem).options(
        selectinload(KnowledgeItem.category),
        selectinload(KnowledgeItem.tags),
    )

    # 应用筛选条件
    if category_id:
        query = query.where(KnowledgeItem.category_id == category_id)
    if tag_id:
        query = query.where(KnowledgeItem.tags.any(Tag.id == tag_id))
    if status:
        query = query.where(KnowledgeItem.status == status)

    # 按创建时间倒序
    query = query.order_by(KnowledgeItem.created_at.desc())

    # 计算总数
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    # 分页
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    result = await db.execute(query)
    items = result.scalars().all()

    return KnowledgeItemListResponse(
        items=[KnowledgeItemResponse.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{item_id}", response_model=KnowledgeItemResponse)
async def get_item(item_id: UUID, db: AsyncSession = Depends(get_db)):
    """获取单个知识条目的详细信息。"""
    result = await db.execute(
        select(KnowledgeItem)
        .options(selectinload(KnowledgeItem.category), selectinload(KnowledgeItem.tags))
        .where(KnowledgeItem.id == item_id)
    )
    item = result.scalar_one_or_none()
    if not item:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="知识条目不存在")
    return item


@router.patch("/{item_id}", response_model=KnowledgeItemResponse)
async def update_item(item_id: UUID, data: KnowledgeItemUpdate, db: AsyncSession = Depends(get_db)):
    """更新知识条目（标题、分类、标签）。"""
    result = await db.execute(
        select(KnowledgeItem)
        .options(selectinload(KnowledgeItem.category), selectinload(KnowledgeItem.tags))
        .where(KnowledgeItem.id == item_id)
    )
    item = result.scalar_one_or_none()
    if not item:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="知识条目不存在")

    if data.title is not None:
        item.title = data.title
    if data.category_id is not None:
        item.category_id = data.category_id
    if data.tag_ids is not None:
        tag_result = await db.execute(select(Tag).where(Tag.id.in_(data.tag_ids)))
        item.tags = tag_result.scalars().all()

    await db.commit()
    await db.refresh(item)
    return item


@router.delete("/{item_id}", status_code=204)
async def delete_item(item_id: UUID, db: AsyncSession = Depends(get_db)):
    """删除知识条目（同时清理关联的文件）。"""
    result = await db.execute(select(KnowledgeItem).where(KnowledgeItem.id == item_id))
    item = result.scalar_one_or_none()
    if not item:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="知识条目不存在")

    # 清理文件（不阻塞，失败不影响删除操作）
    import os
    from app.services.file_storage import file_storage as fs
    try:
        file_path = fs.upload_dir / item.file_path
        if file_path.exists():
            os.remove(file_path)
        if item.thumbnail_path:
            thumb_path = fs.upload_dir / item.thumbnail_path
            if thumb_path.exists():
                os.remove(thumb_path)
    except OSError:
        pass

    # 清理 Qdrant 向量
    try:
        from app.services.qdrant_service import qdrant_service
        import asyncio
        asyncio.create_task(qdrant_service.delete(item.id))
    except Exception:
        pass

    await db.delete(item)
    await db.commit()
