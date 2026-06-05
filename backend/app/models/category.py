"""知识分类 ORM 模型。支持二级分类（通过 parent_id 自引用）。"""
import uuid
from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


class Category(Base):
    __tablename__ = "categories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(50), nullable=False, unique=True, comment="分类名称")
    icon = Column(String(10), default="📂", comment="图标 emoji")
    parent_id = Column(UUID(as_uuid=True), ForeignKey("categories.id", ondelete="SET NULL"), nullable=True, comment="父分类ID，支持二级分类")
    sort_order = Column(Integer, default=0, comment="排序权重")

    # 自引用关系
    parent = relationship("Category", remote_side="Category.id", backref="children")
    # 反向引用：属于该分类的知识条目
    items = relationship("KnowledgeItem", back_populates="category")
