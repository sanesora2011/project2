"""应用配置管理，从环境变量读取所有配置项。"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置类，所有配置项从环境变量或 .env 文件读取。"""

    # 数据库
    database_url: str = "postgresql+asyncpg://kb_user:kb_pass@localhost:5432/knowledge_base"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # OCR 服务
    ocr_service_url: str = "http://localhost:8866/ocr"

    # AI API
    ai_api_url: str = "https://api.openai.com/v1"
    ai_api_key: str = ""
    ai_model: str = "gpt-4o-mini"

    # 文件存储
    upload_dir: str = "./uploads"
    max_upload_size: int = 50 * 1024 * 1024  # 50MB

    # 服务端口
    api_port: int = 8000

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
