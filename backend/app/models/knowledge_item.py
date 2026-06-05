"""知识条目 ORM 模型——系统的核心实体。"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Table
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base

# 多对多关联表：知识条目 ↔ 标签
item_tags = Table(
    "item_tags",
    Base.metadata,
    Column("item_id", UUID(as_uuid=True), ForeignKey("knowledge_items.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", UUID(as_uuid=True), ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)


class KnowledgeItem(Base):
    __tablename__ = "knowledge_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(200), nullable=True, comment="AI生成的标题")
    content_text = Column(Text, nullable=True, comment="OCR提取的全文文本")
    summary = Column(String(200), nullable=True, comment="AI生成的摘要（50-100字）")
    source_url = Column(String(2048), nullable=True, comment="来源URL")
    file_path = Column(String(1024), nullable=False, comment="原始文件存储路径")
    file_type = Column(String(20), nullable=False, default="image", comment="文件类型：image/pdf/doc/audio/video")
    thumbnail_path = Column(String(1024), nullable=True, comment="缩略图路径")
    category_id = Column(UUID(as_uuid=True), ForeignKey("categories.id", ondelete="SET NULL"), nullable=True)
    status = Column(String(20), nullable=False, default="pending", comment="处理状态：pending/processing/ready/failed")
    ocr_raw = Column(Text, nullable=True, comment="OCR原始JSON数据（含文字坐标）")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    # 关联关系
    category = relationship("Category", back_populates="items")
    tags = relationship("Tag", secondary=item_tags, backref="items", lazy="selectin")
