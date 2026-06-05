"""文件存储服务——处理上传文件的保存、缩略图生成、路径管理。"""
import os
import uuid
from pathlib import Path
from datetime import datetime

from PIL import Image

from app.config import settings


class FileStorageService:
    """文件存储服务。负责保存上传文件、生成缩略图、管理存储路径。"""

    def __init__(self):
        self.upload_dir = Path(settings.upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.thumb_dir = self.upload_dir / "thumbnails"
        self.thumb_dir.mkdir(parents=True, exist_ok=True)

    def _generate_path(self, original_filename: str) -> tuple[str, str]:
        """生成存储路径。按年月组织目录，UUID命名避免冲突。

        Returns:
            (file_path, thumbnail_path): 原始文件和缩略图的相对路径
        """
        now = datetime.now()
        year_month = now.strftime("%Y/%m")
        file_id = uuid.uuid4().hex
        ext = Path(original_filename).suffix or ".png"

        rel_dir = Path(year_month)
        file_path = rel_dir / f"{file_id}{ext}"
        thumb_path = Path("thumbnails") / f"{file_id}_thumb.jpg"

        return str(file_path), str(thumb_path)

    async def save_upload(self, content: bytes, filename: str) -> tuple[str, str, str]:
        """保存上传的文件并生成缩略图。

        Args:
            content: 文件二进制内容
            filename: 原始文件名

        Returns:
            (file_path, thumbnail_path, file_type): 文件路径、缩略图路径、文件类型
        """
        file_path, thumb_path = self._generate_path(filename)

        # 确保目录存在
        abs_file = self.upload_dir / file_path
        abs_file.parent.mkdir(parents=True, exist_ok=True)

        # 写入原始文件
        abs_file.write_bytes(content)

        # 判断文件类型并生成缩略图
        file_type = self._detect_type(filename)
        if file_type == "image":
            self._create_thumbnail(content, self.upload_dir / thumb_path)

        return file_path, thumb_path, file_type

    def _detect_type(self, filename: str) -> str:
        """根据扩展名判断文件类型。"""
        ext = Path(filename).suffix.lower()
        type_map = {
            ".png": "image", ".jpg": "image", ".jpeg": "image",
            ".gif": "image", ".webp": "image", ".bmp": "image",
            ".pdf": "pdf",
            ".doc": "doc", ".docx": "doc",
            ".mp3": "audio", ".wav": "audio", ".m4a": "audio",
            ".mp4": "video", ".mov": "video",
        }
        return type_map.get(ext, "other")

    def _create_thumbnail(self, content: bytes, thumb_path: Path, size=(400, 300)):
        """生成缩略图，保持宽高比。"""
        from io import BytesIO
        img = Image.open(BytesIO(content))
        img.thumbnail(size, Image.LANCZOS)
        # 转为RGB以确保JPEG兼容
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        thumb_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(thumb_path, "JPEG", quality=80)


# 全局单例
file_storage = FileStorageService()
