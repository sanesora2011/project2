"""Qdrant 向量数据库服务——存储和检索知识条目的向量表示。"""
from uuid import UUID
import httpx
from app.config import settings


# Qdrant 集合名称
COLLECTION_NAME = "knowledge_items"
# 向量维度（BGE-M3 输出 1024 维）
VECTOR_SIZE = 1024


class QdrantService:
    """Qdrant 向量数据库客户端。"""

    def __init__(self):
        self.base_url = "http://qdrant:6333"

    async def ensure_collection(self):
        """确保集合存在，不存在则创建。"""
        async with httpx.AsyncClient(timeout=10.0) as client:
            # 检查集合是否存在
            resp = await client.get(f"{self.base_url}/collections/{COLLECTION_NAME}")
            if resp.status_code == 200:
                return

            # 创建集合
            await client.put(
                f"{self.base_url}/collections/{COLLECTION_NAME}",
                json={
                    "vectors": {
                        "size": VECTOR_SIZE,
                        "distance": "Cosine",
                    }
                },
            )

    async def upsert(self, item_id: UUID, vector: list[float], payload: dict = None):
        """插入或更新向量。

        Args:
            item_id: 知识条目ID
            vector: 嵌入向量
            payload: 附加元数据（可选）
        """
        await self.ensure_collection()

        async with httpx.AsyncClient(timeout=10.0) as client:
            await client.put(
                f"{self.base_url}/collections/{COLLECTION_NAME}/points",
                json={
                    "points": [
                        {
                            "id": str(item_id),
                            "vector": vector,
                            "payload": payload or {},
                        }
                    ]
                },
            )

    async def search(self, query_vector: list[float], limit: int = 10, score_threshold: float = 0.5) -> list[dict]:
        """语义搜索——返回最相似的条目。

        Args:
            query_vector: 查询向量
            limit: 返回数量
            score_threshold: 相似度阈值

        Returns:
            [{"id": "uuid", "score": 0.95}, ...]
        """
        await self.ensure_collection()

        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(
                f"{self.base_url}/collections/{COLLECTION_NAME}/points/search",
                json={
                    "vector": query_vector,
                    "limit": limit,
                    "score_threshold": score_threshold,
                    "with_payload": False,
                },
            )
            resp.raise_for_status()
            data = resp.json()

        return [{"id": r["id"], "score": r["score"]} for r in data.get("result", [])]

    async def delete(self, item_id: UUID):
        """删除指定条目的向量。"""
        async with httpx.AsyncClient(timeout=10.0) as client:
            await client.post(
                f"{self.base_url}/collections/{COLLECTION_NAME}/points/delete",
                json={"points": [str(item_id)]},
            )


qdrant_service = QdrantService()
