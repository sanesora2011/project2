"""知识条目相关的 Pydantic 请求/响应模型。"""
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel

from app.schemas.tag import TagResponse
from app.schemas.category import CategoryResponse


class KnowledgeItemCreate(BaseModel):
    """创建知识条目请求（由上传接口内部调用，不直接暴露）。"""
    file_path: str
    file_type: str
    thumbnail_path: str | None = None
    source_url: str | None = None


class KnowledgeItemUpdate(BaseModel):
    """更新知识条目请求。支持部分更新。"""
    title: str | None = None
    category_id: UUID | None = None
    tag_ids: list[UUID] | None = None


class KnowledgeItemResponse(BaseModel):
    """知识条目响应。"""
    id: UUID
    title: str | None
    content_text: str | None
    summary: str | None
    source_url: str | None
    file_path: str
    file_type: str
    thumbnail_path: str | None
    category: CategoryResponse | None
    tags: list[TagResponse]
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class KnowledgeItemListResponse(BaseModel):
    """知识条目列表响应（含分页信息）。"""
    items: list[KnowledgeItemResponse]
    total: int
    page: int
    page_size: int
