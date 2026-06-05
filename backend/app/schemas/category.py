"""分类相关的 Pydantic 请求/响应模型。"""
from uuid import UUID
from pydantic import BaseModel


class CategoryCreate(BaseModel):
    """创建分类请求。"""
    name: str
    icon: str = "📂"
    parent_id: UUID | None = None
    sort_order: int = 0


class CategoryResponse(BaseModel):
    """分类响应。"""
    id: UUID
    name: str
    icon: str
    parent_id: UUID | None
    sort_order: int
    item_count: int = 0  # 该分类下的条目数

    model_config = {"from_attributes": True}
