"""标签相关的 Pydantic 请求/响应模型。"""
from uuid import UUID
from pydantic import BaseModel


class TagCreate(BaseModel):
    """创建标签请求。"""
    name: str
    color: str = "#3B82F6"


class TagResponse(BaseModel):
    """标签响应。"""
    id: UUID
    name: str
    color: str
    usage_count: int

    model_config = {"from_attributes": True}
