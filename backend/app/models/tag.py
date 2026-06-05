"""知识标签 ORM 模型。"""
import uuid
from sqlalchemy import Column, String, Integer
from sqlalchemy.dialects.postgresql import UUID

from app.database import Base


class Tag(Base):
    __tablename__ = "tags"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(50), nullable=False, unique=True, comment="标签名称")
    color = Column(String(7), default="#3B82F6", comment="标签颜色（hex格式）")
    usage_count = Column(Integer, default=0, comment="使用次数，用于排序热门标签")
