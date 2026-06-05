# 跨平台知识管理工具 — 实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建一套自部署的跨平台知识管理系统，支持截图/文件一键上传、AI自动OCR+分类+标签+摘要、全文+语义双引擎搜索。

**Architecture:** FastAPI 后端 + React PWA 前端 + PaddleOCR 离线服务 + Celery 异步任务队列，PostgreSQL 存储元数据，Qdrant 存储向量，Docker Compose 一键部署。

**Tech Stack:** Python 3.11+ / FastAPI / SQLAlchemy / Celery / PaddleOCR / React 18+ / TypeScript / Vite / PWA / PostgreSQL 15 / Redis / Qdrant / Docker

**代码规范：** 所有注释使用中文，变量名/函数名使用英文，注释风格遵循现有项目惯例。

---

## 文件结构总览

```
project/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                  # FastAPI 应用入口，挂载路由
│   │   ├── config.py                # 配置管理（环境变量）
│   │   ├── database.py              # SQLAlchemy 引擎 + session
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── knowledge_item.py    # 知识条目 ORM 模型
│   │   │   ├── category.py          # 分类 ORM 模型
│   │   │   └── tag.py               # 标签 ORM 模型
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── knowledge_item.py    # Pydantic 请求/响应模型
│   │   │   ├── category.py
│   │   │   └── tag.py
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── items.py             # 知识条目 CRUD 路由
│   │   │   ├── categories.py        # 分类路由
│   │   │   ├── tags.py              # 标签路由
│   │   │   ├── upload.py            # 文件上传路由
│   │   │   └── search.py            # 搜索路由
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── ocr.py               # PaddleOCR 服务调用
│   │   │   ├── ai_pipeline.py       # AI 处理管道（标题/分类/标签/摘要）
│   │   │   └── file_storage.py      # 文件存储服务
│   │   ├── tasks/
│   │   │   ├── __init__.py
│   │   │   └── processing.py        # Celery 异步任务
│   │   └── ws/
│   │       ├── __init__.py
│   │       └── progress.py          # WebSocket 进度推送
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/
│   ├── alembic.ini
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── public/
│   │   ├── manifest.json            # PWA manifest
│   │   └── icons/                   # PWA 图标
│   ├── src/
│   │   ├── main.tsx                 # React 入口
│   │   ├── App.tsx                  # 路由配置
│   │   ├── api/
│   │   │   ├── client.ts            # Axios 实例 + 拦截器
│   │   │   ├── items.ts             # 知识条目 API
│   │   │   ├── categories.ts        # 分类 API
│   │   │   ├── tags.ts              # 标签 API
│   │   │   └── upload.ts            # 上传 API
│   │   ├── types/
│   │   │   └── index.ts             # TypeScript 类型定义
│   │   ├── hooks/
│   │   │   ├── useItems.ts          # 知识条目数据 hook
│   │   │   ├── useUpload.ts         # 上传 hook
│   │   │   └── useWebSocket.ts      # WebSocket hook
│   │   ├── pages/
│   │   │   ├── HomePage.tsx         # 首页（知识列表）
│   │   │   ├── DetailPage.tsx       # 详情页
│   │   │   ├── SearchPage.tsx       # 搜索页
│   │   │   └── UploadPage.tsx       # 上传页
│   │   ├── components/
│   │   │   ├── Layout.tsx           # 整体布局（三栏）
│   │   │   ├── Sidebar.tsx          # 左侧分类+标签
│   │   │   ├── KnowledgeCard.tsx    # 知识卡片
│   │   │   ├── DetailPanel.tsx      # 右侧快速详情
│   │   │   ├── SearchBar.tsx        # 搜索栏
│   │   │   ├── UploadZone.tsx       # 拖拽上传区
│   │   │   └── ProgressToast.tsx    # 处理进度提示
│   │   └── styles/
│   │       └── globals.css          # 全局样式 + 响应式
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── Dockerfile
├── ocr-service/
│   ├── app.py                       # PaddleOCR HTTP 服务
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

---

## Phase 1：MVP 核心（目标 4-6 周）

> MVP 目标：用户可以通过网页上传截图，系统自动 OCR + AI 整理，支持浏览和搜索。

---

### Task 1: 项目脚手架与配置

**Files:**
- Create: `backend/app/__init__.py`, `backend/app/main.py`, `backend/app/config.py`, `backend/requirements.txt`
- Create: `frontend/` (Vite 脚手架), `ocr-service/app.py`, `ocr-service/requirements.txt`
- Create: `.env.example`, `.gitignore`, `docker-compose.yml`（基础骨架）

- [ ] **Step 1: 创建目录结构**

```bash
mkdir -p backend/app/{models,schemas,api,services,tasks,ws}
mkdir -p frontend
mkdir -p ocr-service
```

- [ ] **Step 2: 编写 `.env.example` 配置文件**

```env
# 数据库
DATABASE_URL=postgresql+asyncpg://kb_user:kb_pass@db:5432/knowledge_base

# Redis
REDIS_URL=redis://redis:6379/0

# OCR 服务
OCR_SERVICE_URL=http://ocr:8866/ocr

# AI API（兼容 OpenAI/Claude 格式）
AI_API_URL=https://api.openai.com/v1
AI_API_KEY=sk-your-key-here
AI_MODEL=gpt-4o-mini

# 文件存储
UPLOAD_DIR=/data/uploads
MAX_UPLOAD_SIZE=52428800

# 服务端口
API_PORT=8000
```

- [ ] **Step 3: 编写 `backend/requirements.txt`**

```
fastapi==0.115.0
uvicorn[standard]==0.30.6
sqlalchemy[asyncio]==2.0.35
asyncpg==0.29.0
alembic==1.13.2
pydantic==2.9.2
pydantic-settings==2.5.2
celery[redis]==5.4.0
python-multipart==0.0.12
httpx==0.27.2
aiofiles==24.1.0
Pillow==10.4.0
websockets==13.0
```

- [ ] **Step 4: 编写 `.gitignore`**

```gitignore
# Python
__pycache__/
*.py[cod]
.venv/
venv/

# Node
node_modules/
dist/

# 环境变量
.env

# 上传文件
uploads/

# IDE
.idea/
.vscode/
*.swp

# Docker
data/

# Superpowers
.superpowers/
```

- [ ] **Step 5: 编写 `backend/app/config.py`**

```python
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
```

- [ ] **Step 6: 编写 `backend/app/main.py`（空骨架）**

```python
"""FastAPI 应用入口，注册路由和中间件。"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="知识库 API",
    description="跨平台知识管理系统后端",
    version="0.1.0",
)

# CORS 配置（开发阶段允许所有来源）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """健康检查端点。"""
    return {"status": "ok", "version": "0.1.0"}
```

- [ ] **Step 7: 前端脚手架（Vite + React + TypeScript）**

```bash
cd frontend
npm create vite@latest . -- --template react-ts
npm install
npm install axios react-router-dom zustand
npm install -D @types/react @types/react-dom
```

- [ ] **Step 8: 编写 `docker-compose.yml`（基础服务骨架）**

```yaml
version: "3.8"

services:
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: kb_user
      POSTGRES_PASSWORD: kb_pass
      POSTGRES_DB: knowledge_base
    ports:
      - "5432:5432"
    volumes:
      - ./data/db:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  api:
    build: ./backend
    ports:
      - "8000:8000"
    env_file:
      - .env
    depends_on:
      - db
      - redis
    volumes:
      - ./data/uploads:/data/uploads

  web:
    build: ./frontend
    ports:
      - "3000:80"
    depends_on:
      - api
```

- [ ] **Step 9: 提交**

```bash
git add -A
git commit -m "feat: 项目脚手架搭建，包含配置、依赖、Docker骨架"
```

---

### Task 2: 数据库模型与迁移

**Files:**
- Create: `backend/app/database.py`
- Create: `backend/app/models/__init__.py`, `backend/app/models/knowledge_item.py`, `backend/app/models/category.py`, `backend/app/models/tag.py`
- Create: `backend/alembic.ini`, `backend/alembic/env.py`

- [ ] **Step 1: 编写数据库连接 `backend/app/database.py`**

```python
"""SQLAlchemy 异步引擎和会话管理。"""
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

engine = create_async_engine(settings.database_url, echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    """所有 ORM 模型的基类。"""
    pass


async def get_db() -> AsyncSession:
    """FastAPI 依赖注入：获取数据库会话。"""
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()
```

- [ ] **Step 2: 编写分类模型 `backend/app/models/category.py`**

```python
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
```

- [ ] **Step 3: 编写标签模型 `backend/app/models/tag.py`**

```python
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
```

- [ ] **Step 4: 编写知识条目模型 `backend/app/models/knowledge_item.py`**

```python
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
```

- [ ] **Step 5: 编写模型 `__init__.py`**

```python
"""数据模型包，统一导出所有ORM模型。"""
from app.models.category import Category
from app.models.tag import Tag
from app.models.knowledge_item import KnowledgeItem, item_tags

__all__ = ["Category", "Tag", "KnowledgeItem", "item_tags"]
```

- [ ] **Step 6: 配置 Alembic 并生成初始迁移**

```bash
cd backend
pip install alembic
alembic init alembic
# 编辑 alembic/env.py 配置异步引擎和目标元数据
```

修改 `backend/alembic/env.py`：

```python
"""Alembic 迁移环境配置——异步模式。"""
import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context
from app.database import Base
from app.config import settings

# 导入所有模型以确保 Base.metadata 包含全部表
from app.models import Category, Tag, KnowledgeItem  # noqa: F401

config = context.config
config.set_main_option("sqlalchemy.url", settings.database_url)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """离线模式：生成 SQL 脚本而非直接执行。"""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """异步模式：在线执行迁移。"""
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    """在线模式：连接数据库并执行迁移。"""
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

- [ ] **Step 7: 生成初始迁移文件**

```bash
cd backend
alembic revision --autogenerate -m "init: categories, tags, knowledge_items"
```

- [ ] **Step 8: 提交**

```bash
git add backend/app/models/ backend/app/database.py backend/alembic/
git commit -m "feat: 数据库模型定义与初始迁移"
```

---

### Task 3: 文件存储服务

**Files:**
- Create: `backend/app/services/__init__.py`, `backend/app/services/file_storage.py`

- [ ] **Step 1: 编写文件存储服务**

```python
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
```

- [ ] **Step 2: 提交**

```bash
git add backend/app/services/
git commit -m "feat: 文件存储服务（保存+缩略图+类型检测）"
```

---

### Task 4: PaddleOCR 服务

**Files:**
- Create: `ocr-service/app.py`, `ocr-service/requirements.txt`, `ocr-service/Dockerfile`

- [ ] **Step 1: 编写 OCR 服务 `ocr-service/requirements.txt`**

```
fastapi==0.115.0
uvicorn[standard]==0.30.6
paddlepaddle==3.0.0
paddleocr==2.9.0
Pillow==10.4.0
python-multipart==0.0.12
```

- [ ] **Step 2: 编写 OCR 服务主程序 `ocr-service/app.py`**

```python
"""PaddleOCR HTTP 服务——接收图片返回识别文字。独立部署，通过 HTTP 调用。"""
from io import BytesIO
from fastapi import FastAPI, File, UploadFile
from paddleocr import PaddleOCR

app = FastAPI(title="OCR Service", version="1.0.0")

# 初始化 PaddleOCR（首次加载模型需要几秒）
# use_angle_cls=True 启用文字方向检测
ocr = PaddleOCR(use_angle_cls=True, lang="ch", use_gpu=False)


@app.post("/ocr")
async def recognize_text(file: UploadFile = File(...)):
    """对上传的图片进行 OCR 文字识别。

    Returns:
        {
            "text": "识别出的完整文本",
            "lines": [{"text": "行文本", "confidence": 0.98, "box": [[x1,y1],...]}]
        }
    """
    content = await file.read()
    # PaddleOCR 接受文件路径或 numpy 数组，此处用字节流传入
    image_bytes = BytesIO(content)
    result = ocr.ocr(image_bytes, cls=True)

    if not result or not result[0]:
        return {"text": "", "lines": []}

    lines = []
    full_text_parts = []
    for line_info in result[0]:
        box = line_info[0]  # 四点坐标
        text = line_info[1][0]  # 识别文字
        confidence = float(line_info[1][1])  # 置信度

        lines.append({
            "text": text,
            "confidence": round(confidence, 4),
            "box": box,
        })
        full_text_parts.append(text)

    full_text = "\n".join(full_text_parts)
    return {"text": full_text, "lines": lines}


@app.get("/health")
async def health():
    return {"status": "ok", "engine": "paddleocr"}
```

- [ ] **Step 3: 编写 OCR Dockerfile `ocr-service/Dockerfile`**

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖（PaddlePaddle 需要）
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgl1-mesa-glx \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8866"]
```

- [ ] **Step 4: 更新 `docker-compose.yml` 添加 OCR 服务**

在 services 下添加：

```yaml
  ocr:
    build: ./ocr-service
    ports:
      - "8866:8866"
    restart: unless-stopped
```

- [ ] **Step 5: 提交**

```bash
git add ocr-service/ docker-compose.yml
git commit -m "feat: PaddleOCR HTTP 服务 + Docker 镜像"
```

---

### Task 5: 后端 OCR 调用服务

**Files:**
- Create: `backend/app/services/ocr.py`

- [ ] **Step 1: 编写 OCR 调用封装**

```python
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
```

- [ ] **Step 2: 提交**

```bash
git add backend/app/services/ocr.py
git commit -m "feat: OCR 服务调用封装"
```

---

### Task 6: AI 处理管道服务

**Files:**
- Create: `backend/app/services/ai_pipeline.py`

- [ ] **Step 1: 编写 AI 处理管道**

```python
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
```

- [ ] **Step 2: 提交**

```bash
git add backend/app/services/ai_pipeline.py
git commit -m "feat: AI 处理管道服务（标题/分类/标签/摘要）"
```

---

### Task 7: Pydantic Schema 定义

**Files:**
- Create: `backend/app/schemas/__init__.py`, `backend/app/schemas/knowledge_item.py`, `backend/app/schemas/category.py`, `backend/app/schemas/tag.py`

- [ ] **Step 1: 编写分类 Schema `backend/app/schemas/category.py`**

```python
"""分类相关的 Pydantic 请求/响应模型。"""
from uuid import UUID
from pydantic import BaseModel


class CategoryCreate(BaseModel):
    """创建分类请求。"""
    name: str
    icon: str = "📂"
    parent_id: UUID | None = None
    sort_order: int = 0


class CategoryResponse(BaseModel):
    """分类响应。"""
    id: UUID
    name: str
    icon: str
    parent_id: UUID | None
    sort_order: int
    item_count: int = 0  # 该分类下的条目数

    model_config = {"from_attributes": True}
```

- [ ] **Step 2: 编写标签 Schema `backend/app/schemas/tag.py`**

```python
"""标签相关的 Pydantic 请求/响应模型。"""
from uuid import UUID
from pydantic import BaseModel


class TagCreate(BaseModel):
    """创建标签请求。"""
    name: str
    color: str = "#3B82F6"


class TagResponse(BaseModel):
    """标签响应。"""
    id: UUID
    name: str
    color: str
    usage_count: int

    model_config = {"from_attributes": True}
```

- [ ] **Step 3: 编写知识条目 Schema `backend/app/schemas/knowledge_item.py`**

```python
"""知识条目相关的 Pydantic 请求/响应模型。"""
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel

from app.schemas.tag import TagResponse
from app.schemas.category import CategoryResponse


class KnowledgeItemCreate(BaseModel):
    """创建知识条目请求（由上传接口内部调用，不直接暴露）。"""
    file_path: str
    file_type: str
    thumbnail_path: str | None = None
    source_url: str | None = None


class KnowledgeItemUpdate(BaseModel):
    """更新知识条目请求。支持部分更新。"""
    title: str | None = None
    category_id: UUID | None = None
    tag_ids: list[UUID] | None = None


class KnowledgeItemResponse(BaseModel):
    """知识条目响应。"""
    id: UUID
    title: str | None
    content_text: str | None
    summary: str | None
    source_url: str | None
    file_path: str
    file_type: str
    thumbnail_path: str | None
    category: CategoryResponse | None
    tags: list[TagResponse]
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class KnowledgeItemListResponse(BaseModel):
    """知识条目列表响应（含分页信息）。"""
    items: list[KnowledgeItemResponse]
    total: int
    page: int
    page_size: int
```

- [ ] **Step 4: 提交**

```bash
git add backend/app/schemas/
git commit -m "feat: Pydantic Schema 定义（分类/标签/知识条目）"
```

---

### Task 8: Celery 异步任务

**Files:**
- Create: `backend/app/tasks/__init__.py`, `backend/app/tasks/processing.py`
- Create: `backend/app/tasks/celery_app.py`

- [ ] **Step 1: 编写 Celery 应用配置 `backend/app/tasks/celery_app.py`**

```python
"""Celery 应用配置——连接 Redis 作为 broker 和 result backend。"""
from celery import Celery
from app.config import settings

celery_app = Celery(
    "knowledge_base",
    broker=settings.redis_url,
    backend=settings.redis_url,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Shanghai",
    enable_utc=True,
    task_track_started=True,
)
```

- [ ] **Step 2: 编写异步处理任务 `backend/app/tasks/processing.py`**

```python
"""异步处理任务——OCR识别 + AI管道，更新数据库状态。"""
import json
import asyncio
from uuid import UUID

from app.tasks.celery_app import celery_app
from app.database import async_session
from app.models.knowledge_item import KnowledgeItem
from app.models.category import Category
from app.models.tag import Tag
from app.services.ocr import ocr_service
from app.services.ai_pipeline import ai_pipeline
from app.services.file_storage import file_storage


async def _process_item(item_id: UUID) -> None:
    """执行完整的AI处理管道：OCR → AI分析 → 更新数据库。"""
    async with async_session() as db:
        # 1. 查找条目
        from sqlalchemy import select
        result = await db.execute(select(KnowledgeItem).where(KnowledgeItem.id == item_id))
        item = result.scalar_one_or_none()
        if not item:
            return

        try:
            # 更新状态为处理中
            item.status = "processing"
            await db.commit()

            # 2. 读取文件内容
            file_content = (file_storage.upload_dir / item.file_path).read_bytes()

            # 3. OCR 识别（仅对图片类型）
            ocr_text = ""
            ocr_json = None
            if item.file_type == "image":
                ocr_result = await ocr_service.recognize(file_content, item.file_path)
                ocr_text = ocr_result.get("text", "")
                ocr_json = json.dumps(ocr_result, ensure_ascii=False)

            # 4. AI 处理管道
            if ocr_text.strip():
                ai_result = await ai_pipeline.process(ocr_text)
            else:
                # 无文字内容使用默认值
                ai_result = {
                    "title": f"图片 ({item.file_path.split('/')[-1]})",
                    "category": "生活与其他",
                    "tags": [],
                    "summary": "",
                }

            # 5. 查找或创建分类
            category_name = ai_result.get("category", "生活与其他")
            cat_result = await db.execute(select(Category).where(Category.name == category_name))
            category = cat_result.scalar_one_or_none()
            if not category:
                category = Category(name=category_name, icon="📂")
                db.add(category)
                await db.flush()

            # 6. 查找或创建标签
            tag_objects = []
            for tag_name in ai_result.get("tags", []):
                tag_name = tag_name.strip()[:50]
                if not tag_name:
                    continue
                tag_result = await db.execute(select(Tag).where(Tag.name == tag_name))
                tag = tag_result.scalar_one_or_none()
                if not tag:
                    tag = Tag(name=tag_name)
                    db.add(tag)
                    await db.flush()
                tag.usage_count += 1
                tag_objects.append(tag)

            # 7. 更新知识条目
            item.title = ai_result.get("title", "未命名")
            item.content_text = ocr_text
            item.summary = ai_result.get("summary", "")
            item.ocr_raw = ocr_json
            item.category_id = category.id
            item.tags = tag_objects
            item.status = "ready"

            await db.commit()

        except Exception as e:
            # 处理失败，记录状态
            item.status = "failed"
            await db.commit()
            raise e


@celery_app.task(name="process_knowledge_item", bind=True)
def process_knowledge_item(self, item_id: str):
    """Celery 任务入口：处理知识条目。

    Args:
        item_id: 知识条目的 UUID 字符串
    """
    loop = asyncio.get_event_loop()
    loop.run_until_complete(_process_item(UUID(item_id)))
```

- [ ] **Step 3: 提交**

```bash
git add backend/app/tasks/
git commit -m "feat: Celery 异步处理任务（OCR + AI管道）"
```

---

### Task 9: 文件上传 API

**Files:**
- Create: `backend/app/api/__init__.py`, `backend/app/api/upload.py`
- Modify: `backend/app/main.py`（注册路由）

- [ ] **Step 1: 编写上传 API `backend/app/api/upload.py`**

```python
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
```

- [ ] **Step 2: 更新 `backend/app/main.py` 注册路由**

在创建 `app` 后、`return app` 前添加：

```python
from app.api.upload import router as upload_router

app.include_router(upload_router)
```

- [ ] **Step 3: 提交**

```bash
git add backend/app/api/ backend/app/main.py
git commit -m "feat: 文件上传 API + 异步处理触发"
```

---

### Task 10: 知识条目 CRUD API

**Files:**
- Create: `backend/app/api/items.py`
- Modify: `backend/app/main.py`

- [ ] **Step 1: 编写知识条目 CRUD API**

```python
"""知识条目 CRUD API——列表查询、详情、更新、删除。"""
from uuid import UUID
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.knowledge_item import KnowledgeItem
from app.models.tag import Tag
from app.schemas.knowledge_item import (
    KnowledgeItemResponse,
    KnowledgeItemListResponse,
    KnowledgeItemUpdate,
)

router = APIRouter(prefix="/api/items", tags=["知识条目"])


@router.get("/", response_model=KnowledgeItemListResponse)
async def list_items(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    category_id: UUID | None = Query(None, description="按分类筛选"),
    tag_id: UUID | None = Query(None, description="按标签筛选"),
    status: str | None = Query(None, description="按状态筛选：pending/processing/ready/failed"),
    db: AsyncSession = Depends(get_db),
):
    """获取知识条目列表，支持分类、标签、状态筛选和分页。"""
    # 构建基础查询
    query = select(KnowledgeItem).options(
        selectinload(KnowledgeItem.category),
        selectinload(KnowledgeItem.tags),
    )

    # 应用筛选条件
    if category_id:
        query = query.where(KnowledgeItem.category_id == category_id)
    if tag_id:
        query = query.where(KnowledgeItem.tags.any(Tag.id == tag_id))
    if status:
        query = query.where(KnowledgeItem.status == status)

    # 按创建时间倒序
    query = query.order_by(KnowledgeItem.created_at.desc())

    # 计算总数
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    # 分页
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    result = await db.execute(query)
    items = result.scalars().all()

    return KnowledgeItemListResponse(
        items=[KnowledgeItemResponse.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{item_id}", response_model=KnowledgeItemResponse)
async def get_item(item_id: UUID, db: AsyncSession = Depends(get_db)):
    """获取单个知识条目的详细信息。"""
    result = await db.execute(
        select(KnowledgeItem)
        .options(selectinload(KnowledgeItem.category), selectinload(KnowledgeItem.tags))
        .where(KnowledgeItem.id == item_id)
    )
    item = result.scalar_one_or_none()
    if not item:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="知识条目不存在")
    return item


@router.patch("/{item_id}", response_model=KnowledgeItemResponse)
async def update_item(item_id: UUID, data: KnowledgeItemUpdate, db: AsyncSession = Depends(get_db)):
    """更新知识条目（标题、分类、标签）。"""
    result = await db.execute(
        select(KnowledgeItem)
        .options(selectinload(KnowledgeItem.category), selectinload(KnowledgeItem.tags))
        .where(KnowledgeItem.id == item_id)
    )
    item = result.scalar_one_or_none()
    if not item:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="知识条目不存在")

    if data.title is not None:
        item.title = data.title
    if data.category_id is not None:
        item.category_id = data.category_id
    if data.tag_ids is not None:
        tag_result = await db.execute(select(Tag).where(Tag.id.in_(data.tag_ids)))
        item.tags = tag_result.scalars().all()

    await db.commit()
    await db.refresh(item)
    return item


@router.delete("/{item_id}", status_code=204)
async def delete_item(item_id: UUID, db: AsyncSession = Depends(get_db)):
    """删除知识条目（同时清理关联的文件）。"""
    result = await db.execute(select(KnowledgeItem).where(KnowledgeItem.id == item_id))
    item = result.scalar_one_or_none()
    if not item:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="知识条目不存在")

    # 清理文件（不阻塞，失败不影响删除操作）
    import os
    from app.services.file_storage import file_storage as fs
    try:
        file_path = fs.upload_dir / item.file_path
        if file_path.exists():
            os.remove(file_path)
        if item.thumbnail_path:
            thumb_path = fs.upload_dir / item.thumbnail_path
            if thumb_path.exists():
                os.remove(thumb_path)
    except OSError:
        pass

    await db.delete(item)
    await db.commit()
```

- [ ] **Step 2: 更新 `backend/app/main.py` 注册路由**

```python
from app.api.items import router as items_router
app.include_router(items_router)
```

- [ ] **Step 3: 提交**

```bash
git add backend/app/api/items.py backend/app/main.py
git commit -m "feat: 知识条目 CRUD API（列表/详情/更新/删除）"
```

---

### Task 11: 分类和标签 API

**Files:**
- Create: `backend/app/api/categories.py`, `backend/app/api/tags.py`
- Modify: `backend/app/main.py`

- [ ] **Step 1: 编写分类 API `backend/app/api/categories.py`**

```python
"""知识分类 API——分类的增删改查。"""
from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.category import Category
from app.models.knowledge_item import KnowledgeItem
from app.schemas.category import CategoryCreate, CategoryResponse

router = APIRouter(prefix="/api/categories", tags=["分类"])


@router.get("/", response_model=list[CategoryResponse])
async def list_categories(db: AsyncSession = Depends(get_db)):
    """获取全部分类列表，含每个分类下的条目数量。"""
    result = await db.execute(select(Category).order_by(Category.sort_order))
    categories = result.scalars().all()

    response = []
    for cat in categories:
        count_result = await db.execute(
            select(func.count(KnowledgeItem.id)).where(KnowledgeItem.category_id == cat.id)
        )
        count = count_result.scalar() or 0
        response.append(CategoryResponse(
            id=cat.id, name=cat.name, icon=cat.icon,
            parent_id=cat.parent_id, sort_order=cat.sort_order,
            item_count=count,
        ))

    return response


@router.post("/", response_model=CategoryResponse, status_code=201)
async def create_category(data: CategoryCreate, db: AsyncSession = Depends(get_db)):
    """创建新分类。"""
    cat = Category(**data.model_dump())
    db.add(cat)
    await db.commit()
    await db.refresh(cat)
    return CategoryResponse(
        id=cat.id, name=cat.name, icon=cat.icon,
        parent_id=cat.parent_id, sort_order=cat.sort_order, item_count=0,
    )


@router.delete("/{category_id}", status_code=204)
async def delete_category(category_id: UUID, db: AsyncSession = Depends(get_db)):
    """删除分类（关联的条目会被设为未分类）。"""
    result = await db.execute(select(Category).where(Category.id == category_id))
    cat = result.scalar_one_or_none()
    if not cat:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="分类不存在")

    # 将该分类下的条目设为未分类
    items_result = await db.execute(
        select(KnowledgeItem).where(KnowledgeItem.category_id == category_id)
    )
    for item in items_result.scalars():
        item.category_id = None

    await db.delete(cat)
    await db.commit()
```

- [ ] **Step 2: 编写标签 API `backend/app/api/tags.py`**

```python
"""知识标签 API——标签的查询、创建、删除。"""
from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.tag import Tag
from app.schemas.tag import TagCreate, TagResponse

router = APIRouter(prefix="/api/tags", tags=["标签"])


@router.get("/", response_model=list[TagResponse])
async def list_tags(db: AsyncSession = Depends(get_db)):
    """获取全部标签，按使用次数降序排列。"""
    result = await db.execute(select(Tag).order_by(Tag.usage_count.desc()))
    return result.scalars().all()


@router.post("/", response_model=TagResponse, status_code=201)
async def create_tag(data: TagCreate, db: AsyncSession = Depends(get_db)):
    """创建新标签。如果标签名已存在则返回已有标签。"""
    existing = await db.execute(select(Tag).where(Tag.name == data.name))
    tag = existing.scalar_one_or_none()
    if tag:
        return tag

    tag = Tag(**data.model_dump())
    db.add(tag)
    await db.commit()
    await db.refresh(tag)
    return tag
```

- [ ] **Step 3: 更新 `backend/app/main.py` 注册路由**

```python
from app.api.categories import router as categories_router
from app.api.tags import router as tags_router

app.include_router(categories_router)
app.include_router(tags_router)
```

- [ ] **Step 4: 提交**

```bash
git add backend/app/api/categories.py backend/app/api/tags.py backend/app/main.py
git commit -m "feat: 分类和标签 API"
```

---

### Task 12: 搜索 API

**Files:**
- Create: `backend/app/api/search.py`
- Modify: `backend/app/main.py`

- [ ] **Step 1: 编写搜索 API `backend/app/api/search.py`**

```python
"""搜索 API——PostgreSQL 全文搜索 + 关键词匹配。"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.knowledge_item import KnowledgeItem
from app.schemas.knowledge_item import KnowledgeItemResponse, KnowledgeItemListResponse

router = APIRouter(prefix="/api/search", tags=["搜索"])


@router.get("/", response_model=KnowledgeItemListResponse)
async def search(
    q: str = Query(..., min_length=1, description="搜索关键词"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """全文搜索知识条目。

    搜索范围：标题、OCR文本内容、AI摘要。
    使用 ILIKE 实现模糊匹配（后续阶段升级为 PostgreSQL tsvector 全文搜索）。
    """
    # 构建模糊搜索条件
    pattern = f"%{q}%"
    conditions = [
        KnowledgeItem.title.ilike(pattern),
        KnowledgeItem.content_text.ilike(pattern),
        KnowledgeItem.summary.ilike(pattern),
    ]

    # 基础查询（只查已就绪的条目）
    base_query = select(KnowledgeItem).options(
        selectinload(KnowledgeItem.category),
        selectinload(KnowledgeItem.tags),
    ).where(
        KnowledgeItem.status == "ready",
        or_(*conditions),
    ).order_by(KnowledgeItem.created_at.desc())

    # 总数
    count_query = select(func.count()).select_from(base_query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    # 分页
    offset = (page - 1) * page_size
    result = await db.execute(base_query.offset(offset).limit(page_size))
    items = result.scalars().all()

    return KnowledgeItemListResponse(
        items=[KnowledgeItemResponse.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )
```

- [ ] **Step 2: 更新 `backend/app/main.py` 注册路由**

```python
from app.api.search import router as search_router
app.include_router(search_router)
```

- [ ] **Step 3: 提交**

```bash
git add backend/app/api/search.py backend/app/main.py
git commit -m "feat: 全文搜索 API"
```

---

### Task 13: WebSocket 进度推送

**Files:**
- Create: `backend/app/ws/__init__.py`, `backend/app/ws/progress.py`
- Modify: `backend/app/main.py`

- [ ] **Step 1: 编写 WebSocket 进度推送**

```python
"""WebSocket 进度推送——向前端实时推送AI处理进度。"""
import json
from uuid import UUID
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter()

# 存储活跃连接：{item_id: [websocket_connections]}
active_connections: dict[str, list[WebSocket]] = {}


async def notify_progress(item_id: UUID, status: str, message: str = ""):
    """向关注某个条目的所有连接推送进度更新。

    Args:
        item_id: 知识条目ID
        status: 处理状态（pending/processing/ready/failed）
        message: 附加消息
    """
    item_key = str(item_id)
    if item_key not in active_connections:
        return

    payload = json.dumps({"item_id": item_key, "status": status, "message": message})
    disconnected = []
    for ws in active_connections[item_key]:
        try:
            await ws.send_text(payload)
        except Exception:
            disconnected.append(ws)

    for ws in disconnected:
        active_connections[item_key].remove(ws)


@router.websocket("/ws/progress/{item_id}")
async def websocket_progress(websocket: WebSocket, item_id: str):
    """WebSocket 端点：监听指定知识条目的处理进度。

    连接后自动推送当前状态，后续每次状态变更都会推送。
    """
    await websocket.accept()

    # 注册连接
    if item_id not in active_connections:
        active_connections[item_id] = []
    active_connections[item_id].append(websocket)

    try:
        # 保持连接，等待客户端断开
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        # 清理断开的连接
        if item_id in active_connections:
            active_connections[item_id] = [
                ws for ws in active_connections[item_id] if ws != websocket
            ]
```

- [ ] **Step 2: 更新 `backend/app/main.py` 注册 WebSocket 路由**

```python
from app.ws.progress import router as ws_router
app.include_router(ws_router)
```

- [ ] **Step 3: 在 Celery 任务中集成进度推送**

修改 `backend/app/tasks/processing.py` 中的 `_process_item` 函数，在状态变更时调用 `notify_progress`：

```python
# 在状态更新处添加进度通知
from app.ws.progress import notify_progress
import asyncio

# 状态变为 processing 时
item.status = "processing"
await db.commit()
asyncio.create_task(notify_progress(item.id, "processing", "开始AI处理..."))

# 处理完成时
item.status = "ready"
await db.commit()
asyncio.create_task(notify_progress(item.id, "ready", "处理完成"))

# 处理失败时
item.status = "failed"
await db.commit()
asyncio.create_task(notify_progress(item.id, "failed", str(e)))
```

- [ ] **Step 4: 提交**

```bash
git add backend/app/ws/ backend/app/main.py backend/app/tasks/processing.py
git commit -m "feat: WebSocket 处理进度实时推送"
```

---

### Task 14: 后端 Dockerfile

**Files:**
- Create: `backend/Dockerfile`

- [ ] **Step 1: 编写后端 Dockerfile**

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# 启动命令：uvicorn + celery worker
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port 8000 & celery -A app.tasks.processing worker --loglevel=info"]
```

- [ ] **Step 2: 提交**

```bash
git add backend/Dockerfile
git commit -m "feat: 后端 Dockerfile"
```

---

### Task 15: 前端基础框架

**Files:**
- Create: `frontend/src/main.tsx`, `frontend/src/App.tsx`, `frontend/src/types/index.ts`, `frontend/src/api/client.ts`
- Create: `frontend/src/styles/globals.css`

- [ ] **Step 1: 编写 TypeScript 类型定义 `frontend/src/types/index.ts`**

```typescript
/** 知识条目状态 */
export type ItemStatus = 'pending' | 'processing' | 'ready' | 'failed';

/** 分类 */
export interface Category {
  id: string;
  name: string;
  icon: string;
  parent_id: string | null;
  sort_order: number;
  item_count: number;
}

/** 标签 */
export interface Tag {
  id: string;
  name: string;
  color: string;
  usage_count: number;
}

/** 知识条目 */
export interface KnowledgeItem {
  id: string;
  title: string | null;
  content_text: string | null;
  summary: string | null;
  source_url: string | null;
  file_path: string;
  file_type: string;
  thumbnail_path: string | null;
  category: Category | null;
  tags: Tag[];
  status: ItemStatus;
  created_at: string;
  updated_at: string;
}

/** 分页列表响应 */
export interface ListResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
}
```

- [ ] **Step 2: 编写 API 客户端 `frontend/src/api/client.ts`**

```typescript
import axios from 'axios';

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api',
  timeout: 30000,
});

// 响应拦截器：统一错误处理
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const message = error.response?.data?.detail || error.message || '请求失败';
    console.error(`[API Error] ${message}`);
    return Promise.reject(error);
  }
);

export default apiClient;
```

- [ ] **Step 3: 编写 API 方法 `frontend/src/api/items.ts`**

```typescript
import apiClient from './client';
import type { KnowledgeItem, ListResponse } from '../types';

/** 获取知识条目列表 */
export async function fetchItems(params: {
  page?: number;
  page_size?: number;
  category_id?: string;
  tag_id?: string;
  status?: string;
}): Promise<ListResponse<KnowledgeItem>> {
  const { data } = await apiClient.get('/items', { params });
  return data;
}

/** 获取单个条目详情 */
export async function fetchItem(id: string): Promise<KnowledgeItem> {
  const { data } = await apiClient.get(`/items/${id}`);
  return data;
}

/** 更新条目 */
export async function updateItem(
  id: string,
  payload: { title?: string; category_id?: string; tag_ids?: string[] }
): Promise<KnowledgeItem> {
  const { data } = await apiClient.patch(`/items/${id}`, payload);
  return data;
}

/** 删除条目 */
export async function deleteItem(id: string): Promise<void> {
  await apiClient.delete(`/items/${id}`);
}

/** 搜索 */
export async function searchItems(
  q: string,
  page = 1,
  page_size = 20
): Promise<ListResponse<KnowledgeItem>> {
  const { data } = await apiClient.get('/search', { params: { q, page, page_size } });
  return data;
}
```

- [ ] **Step 4: 编写上传 API `frontend/src/api/upload.ts`**

```typescript
import apiClient from './client';
import type { KnowledgeItem } from '../types';

/** 上传文件 */
export async function uploadFile(file: File, sourceUrl = ''): Promise<KnowledgeItem> {
  const formData = new FormData();
  formData.append('file', file);
  if (sourceUrl) {
    formData.append('source_url', sourceUrl);
  }
  const { data } = await apiClient.post('/upload/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return data;
}
```

- [ ] **Step 5: 编写 App 路由 `frontend/src/App.tsx`**

```tsx
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { Layout } from './components/Layout';
import { HomePage } from './pages/HomePage';
import { DetailPage } from './pages/DetailPage';
import { SearchPage } from './pages/SearchPage';
import { UploadPage } from './pages/UploadPage';

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<HomePage />} />
          <Route path="/item/:id" element={<DetailPage />} />
          <Route path="/search" element={<SearchPage />} />
          <Route path="/upload" element={<UploadPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
```

- [ ] **Step 6: 编写全局样式 `frontend/src/styles/globals.css`**

```css
/* 全局样式——移动端优先的响应式设计 */
:root {
  --color-primary: #3B82F6;
  --color-bg: #F8FAFC;
  --color-card: #FFFFFF;
  --color-text: #1E293B;
  --color-text-secondary: #64748B;
  --color-border: #E2E8F0;
  --sidebar-width: 220px;
  --detail-width: 280px;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background: var(--color-bg);
  color: var(--color-text);
  line-height: 1.6;
}

/* 桌面端三栏布局 */
@media (min-width: 1024px) {
  .layout-desktop {
    display: grid;
    grid-template-columns: var(--sidebar-width) 1fr var(--detail-width);
    height: 100vh;
  }
}

/* 平板端两栏布局 */
@media (min-width: 768px) and (max-width: 1023px) {
  .layout-tablet {
    display: grid;
    grid-template-columns: var(--sidebar-width) 1fr;
  }
}

/* 手机端单栏布局 */
@media (max-width: 767px) {
  .layout-mobile {
    display: flex;
    flex-direction: column;
  }
}
```

- [ ] **Step 7: 提交**

```bash
git add frontend/src/
git commit -m "feat: 前端基础框架（类型/API/路由/样式）"
```

---

### Task 16: 前端核心组件

**Files:**
- Create: `frontend/src/components/Layout.tsx`, `frontend/src/components/Sidebar.tsx`, `frontend/src/components/KnowledgeCard.tsx`, `frontend/src/components/DetailPanel.tsx`, `frontend/src/components/SearchBar.tsx`, `frontend/src/components/UploadZone.tsx`

- [ ] **Step 1: 编写 Layout 组件**

```tsx
import { Outlet } from 'react-router-dom';
import { Sidebar } from './Sidebar';
import { DetailPanel } from './DetailPanel';
import { useState } from 'react';
import type { KnowledgeItem } from '../types';

export function Layout() {
  const [selectedItem, setSelectedItem] = useState<KnowledgeItem | null>(null);

  return (
    <div className="layout-desktop layout-tablet layout-mobile">
      <Sidebar />
      <main style={{ overflow: 'auto', padding: '16px' }}>
        <Outlet context={{ selectedItem, setSelectedItem }} />
      </main>
      {selectedItem && (
        <DetailPanel item={selectedItem} onClose={() => setSelectedItem(null)} />
      )}
    </div>
  );
}
```

- [ ] **Step 2: 编写 Sidebar 分类+标签组件**

```tsx
import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { fetchCategories } from '../api/categories';
import { fetchTags } from '../api/tags';
import type { Category, Tag } from '../types';

export function Sidebar() {
  const [categories, setCategories] = useState<Category[]>([]);
  const [tags, setTags] = useState<Tag[]>([]);
  const navigate = useNavigate();

  useEffect(() => {
    fetchCategories().then(setCategories);
    fetchTags().then(setTags);
  }, []);

  return (
    <aside style={{
      background: 'var(--color-card)',
      borderRight: '1px solid var(--color-border)',
      padding: '12px',
      overflow: 'auto',
    }}>
      {/* 上传按钮 */}
      <button
        onClick={() => navigate('/upload')}
        style={{
          width: '100%', padding: '10px', marginBottom: '16px',
          background: 'var(--color-primary)', color: '#fff',
          border: 'none', borderRadius: '8px', cursor: 'pointer',
          fontSize: '14px', fontWeight: 600,
        }}
      >
        ➕ 添加知识
      </button>

      {/* 分类列表 */}
      <h3 style={{ fontSize: '14px', color: 'var(--color-text-secondary)', marginBottom: '8px' }}>
        📁 分类
      </h3>
      <nav style={{ marginBottom: '16px' }}>
        <div
          onClick={() => navigate('/')}
          style={{ padding: '6px 10px', cursor: 'pointer', borderRadius: '4px' }}
        >
          📂 全部
        </div>
        {categories.map((cat) => (
          <div
            key={cat.id}
            onClick={() => navigate(`/?category=${cat.id}`)}
            style={{
              padding: '6px 10px', cursor: 'pointer', borderRadius: '4px',
              display: 'flex', justifyContent: 'space-between',
            }}
          >
            <span>{cat.icon} {cat.name}</span>
            <span style={{ color: 'var(--color-text-secondary)', fontSize: '12px' }}>
              {cat.item_count}
            </span>
          </div>
        ))}
      </nav>

      {/* 热门标签 */}
      <h3 style={{ fontSize: '14px', color: 'var(--color-text-secondary)', marginBottom: '8px' }}>
        🏷️ 热门标签
      </h3>
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px' }}>
        {tags.slice(0, 20).map((tag) => (
          <span
            key={tag.id}
            onClick={() => navigate(`/?tag=${tag.id}`)}
            style={{
              background: tag.color + '20', color: tag.color,
              padding: '2px 10px', borderRadius: '12px',
              fontSize: '12px', cursor: 'pointer',
            }}
          >
            {tag.name}
          </span>
        ))}
      </div>
    </aside>
  );
}
```

- [ ] **Step 3: 编写 KnowledgeCard 组件**

```tsx
import type { KnowledgeItem } from '../types';
import { useNavigate } from 'react-router-dom';

interface Props {
  item: KnowledgeItem;
  compact?: boolean;
}

export function KnowledgeCard({ item, compact }: Props) {
  const navigate = useNavigate();

  return (
    <div
      onClick={() => navigate(`/item/${item.id}`)}
      style={{
        background: 'var(--color-card)',
        border: '1px solid var(--color-border)',
        borderRadius: '8px',
        padding: compact ? '12px' : '16px',
        cursor: 'pointer',
        marginBottom: '12px',
        transition: 'box-shadow 0.2s',
      }}
      onMouseEnter={(e) => (e.currentTarget.style.boxShadow = '0 2px 8px rgba(0,0,0,0.1)')}
      onMouseLeave={(e) => (e.currentTarget.style.boxShadow = 'none')}
    >
      <div style={{ display: 'flex', gap: '12px' }}>
        <div style={{ flex: 1 }}>
          <h3 style={{ fontSize: compact ? '14px' : '16px', marginBottom: '4px' }}>
            {item.title || '处理中...'}
          </h3>
          <p style={{
            fontSize: '12px', color: 'var(--color-text-secondary)',
            marginBottom: '8px',
            overflow: 'hidden',
            display: '-webkit-box',
            WebkitLineClamp: 2,
            WebkitBoxOrient: 'vertical',
          }}>
            {item.summary || item.content_text || '等待AI处理...'}
          </p>
          <div style={{ display: 'flex', gap: '6px', alignItems: 'center', flexWrap: 'wrap' }}>
            {item.tags.map((tag) => (
              <span key={tag.id} style={{
                background: tag.color + '15', color: tag.color,
                padding: '1px 8px', borderRadius: '10px', fontSize: '11px',
              }}>
                {tag.name}
              </span>
            ))}
            <span style={{ color: 'var(--color-text-secondary)', fontSize: '11px' }}>
              {formatTime(item.created_at)} · {item.file_type === 'image' ? '📷截图' : '📄文件'}
            </span>
          </div>
        </div>
        {/* 缩略图 */}
        {item.thumbnail_path && (
          <img
            src={`/uploads/${item.thumbnail_path}`}
            alt=""
            style={{
              width: compact ? '60px' : '80px',
              height: compact ? '45px' : '60px',
              objectFit: 'cover',
              borderRadius: '4px',
              flexShrink: 0,
            }}
          />
        )}
      </div>
    </div>
  );
}

/** 格式化时间为相对时间 */
function formatTime(dateStr: string): string {
  const diff = Date.now() - new Date(dateStr).getTime();
  const minutes = Math.floor(diff / 60000);
  if (minutes < 1) return '刚刚';
  if (minutes < 60) return `${minutes}分钟前`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}小时前`;
  const days = Math.floor(hours / 24);
  if (days < 30) return `${days}天前`;
  return new Date(dateStr).toLocaleDateString('zh-CN');
}
```

- [ ] **Step 4: 编写 DetailPanel 右侧详情组件**

```tsx
import type { KnowledgeItem } from '../types';

interface Props {
  item: KnowledgeItem;
  onClose: () => void;
}

export function DetailPanel({ item, onClose }: Props) {
  return (
    <aside style={{
      background: 'var(--color-card)',
      borderLeft: '1px solid var(--color-border)',
      padding: '16px',
      overflow: 'auto',
      fontSize: '13px',
    }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '12px' }}>
        <h3 style={{ fontSize: '14px' }}>📋 快速详情</h3>
        <button onClick={onClose} style={{ border: 'none', background: 'none', cursor: 'pointer' }}>
          ✕
        </button>
      </div>

      <div style={{ lineHeight: 2 }}>
        <p>📅 {new Date(item.created_at).toLocaleDateString('zh-CN')}</p>
        <p>📁 {item.category?.icon} {item.category?.name || '未分类'}</p>
        <p>
          🏷️ {item.tags.length > 0
            ? item.tags.map((t) => t.name).join(', ')
            : '无标签'}
        </p>
        <p>🔗 {item.source_url ? '有来源链接' : '来自上传'}</p>
        <p>📄 {item.file_type}</p>
      </div>

      {item.summary && (
        <div style={{
          marginTop: '12px', padding: '10px',
          background: 'var(--color-bg)', borderRadius: '6px',
        }}>
          <strong>💡 AI摘要：</strong>
          <p style={{ marginTop: '4px', color: 'var(--color-text-secondary)' }}>
            {item.summary}
          </p>
        </div>
      )}
    </aside>
  );
}
```

- [ ] **Step 5: 编写 SearchBar 搜索组件**

```tsx
import { useState, FormEvent } from 'react';
import { useNavigate } from 'react-router-dom';

export function SearchBar() {
  const [query, setQuery] = useState('');
  const navigate = useNavigate();

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      navigate(`/search?q=${encodeURIComponent(query.trim())}`);
    }
  };

  return (
    <form onSubmit={handleSubmit} style={{ marginBottom: '16px' }}>
      <input
        type="search"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder="🔍 搜索知识库...（支持关键词）"
        style={{
          width: '100%', padding: '10px 16px',
          border: '1px solid var(--color-border)',
          borderRadius: '8px', fontSize: '14px',
          outline: 'none',
        }}
      />
    </form>
  );
}
```

- [ ] **Step 6: 编写 UploadZone 上传组件**

```tsx
import { useState, useCallback, DragEvent } from 'react';
import { uploadFile } from '../api/upload';
import { useNavigate } from 'react-router-dom';
import type { KnowledgeItem } from '../types';

export function UploadZone() {
  const [uploading, setUploading] = useState(false);
  const [dragOver, setDragOver] = useState(false);
  const navigate = useNavigate();

  const handleUpload = useCallback(async (file: File) => {
    setUploading(true);
    try {
      const item: KnowledgeItem = await uploadFile(file);
      alert(`上传成功！文件正在后台处理中，处理完成后即可搜索。`);
      navigate(`/item/${item.id}`);
    } catch (err) {
      alert('上传失败，请重试');
    } finally {
      setUploading(false);
    }
  }, [navigate]);

  const handleDrop = (e: DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files[0];
    if (file) handleUpload(file);
  };

  return (
    <div
      onDrop={handleDrop}
      onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
      onDragLeave={() => setDragOver(false)}
      style={{
        border: `2px dashed ${dragOver ? 'var(--color-primary)' : 'var(--color-border)'}`,
        borderRadius: '12px',
        padding: '48px 24px',
        textAlign: 'center',
        background: dragOver ? '#EFF6FF' : 'var(--color-card)',
        transition: 'all 0.2s',
      }}
    >
      <p style={{ fontSize: '36px', marginBottom: '12px' }}>
        {uploading ? '⏳' : '📤'}
      </p>
      <p style={{ fontSize: '16px', fontWeight: 600, marginBottom: '8px' }}>
        {uploading ? '上传中...' : '拖拽文件到此处上传'}
      </p>
      <p style={{ color: 'var(--color-text-secondary)', fontSize: '13px', marginBottom: '16px' }}>
        支持 JPG、PNG、GIF、PDF、Word 等格式
      </p>
      <label style={{
        display: 'inline-block', padding: '8px 24px',
        background: 'var(--color-primary)', color: '#fff',
        borderRadius: '8px', cursor: 'pointer', fontSize: '14px',
      }}>
        选择文件
        <input
          type="file"
          hidden
          onChange={(e) => {
            const file = e.target.files?.[0];
            if (file) handleUpload(file);
          }}
        />
      </label>
    </div>
  );
}
```

- [ ] **Step 7: 提交**

```bash
git add frontend/src/components/
git commit -m "feat: 前端核心组件（Layout/Sidebar/KnowledgeCard/DetailPanel/SearchBar/UploadZone）"
```

---

### Task 17: 前端页面实现

**Files:**
- Create: `frontend/src/pages/HomePage.tsx`, `frontend/src/pages/DetailPage.tsx`, `frontend/src/pages/SearchPage.tsx`, `frontend/src/pages/UploadPage.tsx`

- [ ] **Step 1: 编写首页 `frontend/src/pages/HomePage.tsx`**

```tsx
import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { fetchItems } from '../api/items';
import { SearchBar } from '../components/SearchBar';
import { KnowledgeCard } from '../components/KnowledgeCard';
import type { KnowledgeItem } from '../types';

export function HomePage() {
  const [items, setItems] = useState<KnowledgeItem[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [searchParams] = useSearchParams();

  const categoryId = searchParams.get('category') || undefined;
  const tagId = searchParams.get('tag') || undefined;

  useEffect(() => {
    fetchItems({ page, category_id: categoryId, tag_id: tagId, status: 'ready' })
      .then((res) => {
        setItems(res.items);
        setTotal(res.total);
      });
  }, [page, categoryId, tagId]);

  return (
    <div>
      <SearchBar />
      <p style={{ marginBottom: '12px', color: 'var(--color-text-secondary)', fontSize: '13px' }}>
        共 {total} 条知识
      </p>
      {items.map((item) => (
        <KnowledgeCard key={item.id} item={item} compact />
      ))}
      {total > 20 && (
        <div style={{ display: 'flex', justifyContent: 'center', gap: '8px', marginTop: '16px' }}>
          <button
            disabled={page <= 1}
            onClick={() => setPage((p) => p - 1)}
            style={{ padding: '6px 16px', borderRadius: '6px', border: '1px solid var(--color-border)' }}
          >
            上一页
          </button>
          <span style={{ lineHeight: '32px', fontSize: '13px' }}>
            第 {page} / {Math.ceil(total / 20)} 页
          </span>
          <button
            disabled={page >= Math.ceil(total / 20)}
            onClick={() => setPage((p) => p + 1)}
            style={{ padding: '6px 16px', borderRadius: '6px', border: '1px solid var(--color-border)' }}
          >
            下一页
          </button>
        </div>
      )}
    </div>
  );
}
```

- [ ] **Step 2: 编写详情页 `frontend/src/pages/DetailPage.tsx`**

```tsx
import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { fetchItem, deleteItem } from '../api/items';
import type { KnowledgeItem } from '../types';

export function DetailPage() {
  const { id } = useParams<{ id: string }>();
  const [item, setItem] = useState<KnowledgeItem | null>(null);
  const navigate = useNavigate();

  useEffect(() => {
    if (id) fetchItem(id).then(setItem);
  }, [id]);

  // 轮询：如果还在处理中，每3秒刷新
  useEffect(() => {
    if (!item || item.status === 'ready' || item.status === 'failed') return;
    const timer = setInterval(() => {
      if (id) fetchItem(id).then(setItem);
    }, 3000);
    return () => clearInterval(timer);
  }, [item?.status, id]);

  if (!item) return <p>加载中...</p>;

  const handleDelete = async () => {
    if (!confirm('确定删除该知识条目？')) return;
    await deleteItem(item.id);
    navigate('/');
  };

  return (
    <div style={{ maxWidth: '800px', margin: '0 auto' }}>
      {/* 状态提示 */}
      {item.status === 'processing' && (
        <div style={{
          background: '#FEF3C7', padding: '12px', borderRadius: '8px',
          marginBottom: '16px', fontSize: '14px',
        }}>
          ⏳ AI正在处理中，请稍候...
        </div>
      )}

      {/* 原始截图/文件 */}
      <div style={{
        background: 'var(--color-card)', borderRadius: '8px',
        padding: '16px', marginBottom: '16px', border: '1px solid var(--color-border)',
      }}>
        <img
          src={`/uploads/${item.file_path}`}
          alt={item.title || ''}
          style={{ maxWidth: '100%', maxHeight: '500px', objectFit: 'contain' }}
        />
      </div>

      {/* AI处理结果 */}
      <div style={{ background: 'var(--color-card)', borderRadius: '8px', padding: '16px', border: '1px solid var(--color-border)' }}>
        <h1 style={{ fontSize: '20px', marginBottom: '12px' }}>
          {item.title || '处理中...'}
        </h1>

        <div style={{ marginBottom: '16px' }}>
          <p style={{ color: 'var(--color-text-secondary)', fontSize: '13px', marginBottom: '4px' }}>
            📁 {item.category?.icon} {item.category?.name || '未分类'}
          </p>
          <div style={{ display: 'flex', gap: '4px', flexWrap: 'wrap' }}>
            {item.tags.map((tag) => (
              <span key={tag.id} style={{
                background: tag.color + '15', color: tag.color,
                padding: '2px 10px', borderRadius: '12px', fontSize: '12px',
              }}>
                {tag.name}
              </span>
            ))}
          </div>
        </div>

        {item.summary && (
          <div style={{
            background: 'var(--color-bg)', padding: '12px',
            borderRadius: '6px', marginBottom: '16px',
          }}>
            <strong>💡 AI摘要</strong>
            <p style={{ marginTop: '4px', color: 'var(--color-text-secondary)' }}>{item.summary}</p>
          </div>
        )}

        {item.content_text && (
          <div style={{ marginTop: '16px' }}>
            <h3 style={{ marginBottom: '8px' }}>📝 OCR文本</h3>
            <pre style={{
              background: 'var(--color-bg)', padding: '12px',
              borderRadius: '6px', fontSize: '13px',
              whiteSpace: 'pre-wrap', wordBreak: 'break-word',
            }}>
              {item.content_text}
            </pre>
          </div>
        )}

        {item.source_url && (
          <p style={{ marginTop: '12px', fontSize: '13px' }}>
            🔗 <a href={item.source_url} target="_blank" rel="noopener">
              {item.source_url}
            </a>
          </p>
        )}

        <div style={{ marginTop: '20px', display: 'flex', gap: '8px' }}>
          <button
            onClick={handleDelete}
            style={{
              padding: '8px 20px', background: '#EF4444', color: '#fff',
              border: 'none', borderRadius: '6px', cursor: 'pointer',
            }}
          >
            删除
          </button>
        </div>
      </div>
    </div>
  );
}
```

- [ ] **Step 3: 编写搜索页 `frontend/src/pages/SearchPage.tsx`**

```tsx
import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { searchItems } from '../api/items';
import { SearchBar } from '../components/SearchBar';
import { KnowledgeCard } from '../components/KnowledgeCard';
import type { KnowledgeItem } from '../types';

export function SearchPage() {
  const [searchParams] = useSearchParams();
  const query = searchParams.get('q') || '';
  const [items, setItems] = useState<KnowledgeItem[]>([]);
  const [total, setTotal] = useState(0);

  useEffect(() => {
    if (query) {
      searchItems(query).then((res) => {
        setItems(res.items);
        setTotal(res.total);
      });
    }
  }, [query]);

  return (
    <div>
      <SearchBar />
      {query ? (
        <>
          <p style={{ marginBottom: '12px', color: 'var(--color-text-secondary)', fontSize: '13px' }}>
            搜索「{query}」共找到 {total} 条结果
          </p>
          {items.length === 0 ? (
            <p style={{ textAlign: 'center', color: 'var(--color-text-secondary)', padding: '48px' }}>
              没有找到相关内容
            </p>
          ) : (
            items.map((item) => <KnowledgeCard key={item.id} item={item} compact />)
          )}
        </>
      ) : (
        <p style={{ textAlign: 'center', color: 'var(--color-text-secondary)', padding: '48px' }}>
          请输入搜索关键词
        </p>
      )}
    </div>
  );
}
```

- [ ] **Step 4: 编写上传页 `frontend/src/pages/UploadPage.tsx`**

```tsx
import { UploadZone } from '../components/UploadZone';

export function UploadPage() {
  return (
    <div style={{ maxWidth: '600px', margin: '40px auto' }}>
      <h2 style={{ marginBottom: '20px' }}>📤 添加知识</h2>
      <UploadZone />
      <p style={{
        marginTop: '16px', color: 'var(--color-text-secondary)',
        fontSize: '13px', textAlign: 'center',
      }}>
        上传后系统会自动进行 OCR 识别和 AI 整理
      </p>
    </div>
  );
}
```

- [ ] **Step 5: 编写分类/标签 API 前端方法 `frontend/src/api/categories.ts`** 和 **`frontend/src/api/tags.ts`**

```typescript
// frontend/src/api/categories.ts
import apiClient from './client';
import type { Category } from '../types';

export async function fetchCategories(): Promise<Category[]> {
  const { data } = await apiClient.get('/categories/');
  return data;
}
```

```typescript
// frontend/src/api/tags.ts
import apiClient from './client';
import type { Tag } from '../types';

export async function fetchTags(): Promise<Tag[]> {
  const { data } = await apiClient.get('/tags/');
  return data;
}
```

- [ ] **Step 6: 提交**

```bash
git add frontend/src/pages/ frontend/src/api/categories.ts frontend/src/api/tags.ts
git commit -m "feat: 前端页面实现（首页/详情/搜索/上传）"
```

---

### Task 18: PWA 配置与前端 Dockerfile

**Files:**
- Create: `frontend/public/manifest.json`, `frontend/public/icons/` （PWA 图标说明）
- Create: `frontend/Dockerfile`, `frontend/nginx.conf`

- [ ] **Step 1: 编写 PWA Manifest `frontend/public/manifest.json`**

```json
{
  "name": "知识库",
  "short_name": "知识库",
  "description": "跨平台知识管理系统",
  "start_url": "/",
  "display": "standalone",
  "background_color": "#F8FAFC",
  "theme_color": "#3B82F6",
  "orientation": "any",
  "icons": [
    {
      "src": "/icons/icon-192.png",
      "sizes": "192x192",
      "type": "image/png"
    },
    {
      "src": "/icons/icon-512.png",
      "sizes": "512x512",
      "type": "image/png"
    }
  ]
}
```

- [ ] **Step 2: 更新 `frontend/index.html` 添加 PWA 引用**

```html
<!DOCTYPE html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <meta name="theme-color" content="#3B82F6" />
    <link rel="manifest" href="/manifest.json" />
    <link rel="apple-touch-icon" href="/icons/icon-192.png" />
    <title>知识库</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

- [ ] **Step 3: 编写前端 Dockerfile**

```dockerfile
# 构建阶段
FROM node:20-alpine AS builder
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

# 运行阶段
FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

- [ ] **Step 4: 编写 Nginx 配置 `frontend/nginx.conf`**

```nginx
server {
    listen 80;
    server_name localhost;
    root /usr/share/nginx/html;
    index index.html;

    # 前端路由 SPA 支持
    location / {
        try_files $uri $uri/ /index.html;
    }

    # API 反向代理
    location /api/ {
        proxy_pass http://api:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # 上传文件代理
    location /uploads/ {
        proxy_pass http://api:8000;
    }

    # WebSocket 代理
    location /ws/ {
        proxy_pass http://api:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

- [ ] **Step 5: 提交**

```bash
git add frontend/public/ frontend/index.html frontend/Dockerfile frontend/nginx.conf
git commit -m "feat: PWA 配置 + 前端 Dockerfile + Nginx 反向代理"
```

---

### Task 19: Docker Compose 最终组装与测试

**Files:**
- Modify: `docker-compose.yml`（完整配置）
- Modify: `backend/Dockerfile`（完善）
- Create: `README.md`

- [ ] **Step 1: 完善 `docker-compose.yml`**

```yaml
version: "3.8"

services:
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: kb_user
      POSTGRES_PASSWORD: kb_pass
      POSTGRES_DB: knowledge_base
    volumes:
      - ./data/db:/var/lib/postgresql/data
    restart: unless-stopped
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U kb_user -d knowledge_base"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  ocr:
    build: ./ocr-service
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8866/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  api:
    build: ./backend
    ports:
      - "8000:8000"
    env_file:
      - .env
    environment:
      - DATABASE_URL=postgresql+asyncpg://kb_user:kb_pass@db:5432/knowledge_base
      - REDIS_URL=redis://redis:6379/0
      - OCR_SERVICE_URL=http://ocr:8866/ocr
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_healthy
      ocr:
        condition: service_healthy
    volumes:
      - ./data/uploads:/data/uploads
    restart: unless-stopped

  web:
    build: ./frontend
    ports:
      - "3000:80"
    depends_on:
      - api
    restart: unless-stopped

  # 可选：nginx 反向代理（生产环境用）
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf
      - ./data/certbot:/etc/letsencrypt
    depends_on:
      - api
      - web
    restart: unless-stopped
    profiles:
      - production
```

- [ ] **Step 2: 编写 `README.md`**

```markdown
# 知识库 — 跨平台知识管理系统

一键截图采集，AI 自动整理，双引擎搜索，全平台访问。

## 快速开始

### 1. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env，填写你的 AI API Key
```

### 2. 启动所有服务

```bash
docker compose up -d
```

### 3. 访问

- 前端界面：http://localhost:3000
- API 文档：http://localhost:8000/docs

### 4. 停止

```bash
docker compose down
```

## 目录结构

```
├── backend/          # FastAPI 后端
├── frontend/         # React PWA 前端
├── ocr-service/      # PaddleOCR 服务
├── docker-compose.yml
└── data/             # 持久化数据（自动创建）
```

## 硬件要求

- CPU: 2核+
- 内存: 4GB+
- 磁盘: 取决于知识库大小
```

- [ ] **Step 3: 提交**

```bash
git add docker-compose.yml README.md
git commit -m "feat: Docker Compose 完整编排 + README 文档"
```

---

## Phase 2：采集工具（后续阶段概要）

### Task 20: Tauri 桌面截图工具

- 创建 Tauri + React 项目
- 实现全局快捷键截图（`Ctrl+Shift+K`）
- 实现截图标注功能（箭头、高亮、文字）
- 实现一键上传到知识库 API
- 系统托盘常驻
- 打包 Windows/macOS/Linux 安装包

### Task 21: 浏览器剪藏插件

- 创建 Chrome Extension Manifest V3 项目
- 实现整页截图 / 可见区域 / 选中内容三种模式
- 自动提取当前页面 URL 作为来源
- 一键发送到知识库 API

### Task 22: 移动端 PWA 采集

- 实现拍照上传功能（`<input capture="environment">`）
- 接入 Web Share Target API（Android）
- 优化移动端上传界面

---

## Phase 3：智能搜索（后续阶段概要）

### Task 23: Qdrant 向量数据库集成

- 添加 Qdrant 服务到 docker-compose.yml
- 实现向量存储和检索
- BGE-M3 嵌入模型部署

### Task 24: 语义搜索

- 后端语义搜索 API
- 前端搜索 UI（关键词 + 语义混合搜索）
- 相关推荐（基于向量相似度）

---

## Phase 4：体验优化（后续阶段概要）

### Task 25: 批量导入与导出

- 批量文件上传
- 导出为 Markdown / PDF
- 数据备份与恢复

### Task 26: 深色模式与性能优化

- CSS 变量切换深色模式
- 前端虚拟列表优化大量数据
- 图片懒加载
