"""知识标签 API——标签的查询、创建、删除。"""
from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.tag import Tag
from app.schemas.tag import TagCreate, TagResponse

router = APIRouter(prefix="/api/tags", tags=["标签"])


@router.get("/", response_model=list[TagResponse])
async def list_tags(db: AsyncSession = Depends(get_db)):
    """获取全部标签，按使用次数降序排列。"""
    result = await db.execute(select(Tag).order_by(Tag.usage_count.desc()))
    return result.scalars().all()


@router.post("/", response_model=TagResponse, status_code=201)
async def create_tag(data: TagCreate, db: AsyncSession = Depends(get_db)):
    """创建新标签。如果标签名已存在则返回已有标签。"""
    existing = await db.execute(select(Tag).where(Tag.name == data.name))
    tag = existing.scalar_one_or_none()
    if tag:
        return tag

    tag = Tag(**data.model_dump())
    db.add(tag)
    await db.commit()
    await db.refresh(tag)
    return tag
