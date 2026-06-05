"""OCR 服务调用封装——向 OCR 服务发送 HTTP 请求获取识别结果。"""
import httpx

from app.config import settings


class OCRService:
    """OCR 服务客户端。封装对 PaddleOCR HTTP 服务的调用。"""

    def __init__(self):
        self.base_url = settings.ocr_service_url

    async def recognize(self, file_content: bytes, filename: str) -> dict:
        """调用 OCR 服务识别图片文字。

        Args:
            file_content: 图片二进制内容
            filename: 原始文件名

        Returns:
            {"text": "完整文本", "lines": [{"text": "...", "confidence": 0.98, "box": [...]}]}
        """
        async with httpx.AsyncClient(timeout=30.0) as client:
            files = {"file": (filename, file_content, "application/octet-stream")}
            response = await client.post(f"{self.base_url}", files=files)
            response.raise_for_status()
            return response.json()


ocr_service = OCRService()
