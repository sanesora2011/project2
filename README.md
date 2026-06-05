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
