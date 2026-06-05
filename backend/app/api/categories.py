"""知识分类 API——分类的增删改查。"""
from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.category import Category
from app.models.knowledge_item import KnowledgeItem
from app.schemas.category import CategoryCreate, CategoryResponse

router = APIRouter(prefix="/api/categories", tags=["分类"])


@router.get("/", response_model=list[CategoryResponse])
async def list_categories(db: AsyncSession = Depends(get_db)):
    """获取全部分类列表，含每个分类下的条目数量。"""
    result = await db.execute(select(Category).order_by(Category.sort_order))
    categories = result.scalars().all()

    response = []
    for cat in categories:
        count_result = await db.execute(
            select(func.count(KnowledgeItem.id)).where(KnowledgeItem.category_id == cat.id)
        )
        count = count_result.scalar() or 0
        response.append(CategoryResponse(
            id=cat.id, name=cat.name, icon=cat.icon,
            parent_id=cat.parent_id, sort_order=cat.sort_order,
            item_count=count,
        ))

    return response


@router.post("/", response_model=CategoryResponse, status_code=201)
async def create_category(data: CategoryCreate, db: AsyncSession = Depends(get_db)):
    """创建新分类。"""
    cat = Category(**data.model_dump())
    db.add(cat)
    await db.commit()
    await db.refresh(cat)
    return CategoryResponse(
        id=cat.id, name=cat.name, icon=cat.icon,
        parent_id=cat.parent_id, sort_order=cat.sort_order, item_count=0,
    )


@router.delete("/{category_id}", status_code=204)
async def delete_category(category_id: UUID, db: AsyncSession = Depends(get_db)):
    """删除分类（关联的条目会被设为未分类）。"""
    result = await db.execute(select(Category).where(Category.id == category_id))
    cat = result.scalar_one_or_none()
    if not cat:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="分类不存在")

    # 将该分类下的条目设为未分类
    items_result = await db.execute(
        select(KnowledgeItem).where(KnowledgeItem.category_id == category_id)
    )
    for item in items_result.scalars():
        item.category_id = None

    await db.delete(cat)
    await db.commit()
