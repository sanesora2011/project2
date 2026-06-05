"""AI 处理管道——调用大模型完成标题生成、分类匹配、标签提取、摘要生成。"""
import json
import httpx
import re

from app.config import settings


# AI 提示词模板
SYSTEM_PROMPT = """你是一个知识整理助手。根据用户提供的文字内容，完成以下任务并返回JSON格式结果：

1. **title**：生成一个精准的标题（10-20字），概括核心内容
2. **category**：从预设分类中选择最匹配的一个（返回分类名称）
3. **tags**：提取3-8个关键词标签
4. **summary**：生成50-100字的内容摘要

预设分类列表：["编程开发", "AI与机器学习", "设计与产品", "管理与效率", "生活与其他"]

请严格返回以下JSON格式（不要包含其他文字）：
{
  "title": "标题内容",
  "category": "分类名称",
  "tags": ["标签1", "标签2", "标签3"],
  "summary": "摘要内容"
}"""


class AIPipelineService:
    """AI 处理管道服务。一次调用大模型完成标题+分类+标签+摘要。"""

    def __init__(self):
        self.api_url = f"{settings.ai_api_url}/chat/completions"
        self.api_key = settings.ai_api_key
        self.model = settings.ai_model

    async def process(self, text_content: str) -> dict:
        """对文本内容执行 AI 处理管道。

        Args:
            text_content: OCR 识别出的文本内容

        Returns:
            {"title": str, "category": str, "tags": [str], "summary": str}
        """
        # 截断过长文本（保留前 4000 字符，足够判断内容）
        truncated = text_content[:4000] if len(text_content) > 4000 else text_content

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"请分析以下内容：\n\n{truncated}"},
            ],
            "temperature": 0.3,
            "max_tokens": 500,
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(self.api_url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()

        # 解析AI返回的JSON
        ai_text = data["choices"][0]["message"]["content"]
        return self._parse_response(ai_text)

    def _parse_response(self, text: str) -> dict:
        """从AI回复中提取JSON，处理可能的markdown代码块包裹。"""
        # 尝试直接解析
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # 尝试提取 ```json ... ``` 代码块
        json_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except json.JSONDecodeError:
                pass

        # 解析失败返回默认值
        return {
            "title": "未命名知识点",
            "category": "生活与其他",
            "tags": [],
            "summary": text[:100],
        }


ai_pipeline = AIPipelineService()
