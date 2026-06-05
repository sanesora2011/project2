"""文本向量嵌入服务——将文本转为向量用于语义搜索。"""
import httpx
from app.config import settings


class EmbeddingService:
    """向量嵌入服务客户端。

    支持两种模式：
    1. 本地 BGE-M3 模型（通过单独的 embedding 服务）
    2. 兼容 OpenAI 的 API（如硅基流动、DeepSeek等）
    """

    def __init__(self):
        # 使用兼容 OpenAI 的 embeddings API
        self.api_url = f"{settings.ai_api_url}/embeddings"
        self.api_key = settings.ai_api_key
        self.model = "bge-m3"  # 默认使用 BGE-M3

    async def embed(self, text: str) -> list[float]:
        """将文本转换为向量。

        Args:
            text: 要嵌入的文本

        Returns:
            1024维浮点数向量
        """
        # 截断过长文本
        truncated = text[:8000] if len(text) > 8000 else text

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "input": truncated,
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(self.api_url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()

        return data["data"][0]["embedding"]

    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """批量将文本转为向量。"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "input": [t[:8000] for t in texts],
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(self.api_url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()

        return [item["embedding"] for item in data["data"]]


embedding_service = EmbeddingService()
