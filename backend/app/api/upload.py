"""文件上传 API——接收上传文件并触发异步处理。"""
from uuid import UUID
from fastapi import APIRouter, UploadFile, File, Depends, Form
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services.file_storage import file_storage
from app.models.knowledge_item import KnowledgeItem
from app.schemas.knowledge_item import KnowledgeItemResponse
from app.tasks.processing import process_knowledge_item

router = APIRouter(prefix="/api/upload", tags=["上传"])


@router.post("/", response_model=KnowledgeItemResponse, status_code=202)
async def upload_file(
    file: UploadFile = File(...),
    source_url: str = Form(default=""),
    db: AsyncSession = Depends(get_db),
):
    """上传文件到知识库。

    文件上传后立即返回，后台异步执行 OCR 和 AI 处理管道。
    处理状态可通过 WebSocket 或轮询接口获取。

    Args:
        file: 上传的文件
        source_url: 可选来源URL
    """
    # 保存文件
    content = await file.read()
    file_path, thumb_path, file_type = await file_storage.save_upload(
        content, file.filename or "unknown.png"
    )

    # 创建数据库记录
    item = KnowledgeItem(
        file_path=file_path,
        file_type=file_type,
        thumbnail_path=thumb_path if thumb_path else None,
        source_url=source_url if source_url else None,
        status="pending",
    )
    db.add(item)
    await db.commit()
    await db.refresh(item)

    # 触发 Celery 异步处理
    process_knowledge_item.delay(str(item.id))

    return item
