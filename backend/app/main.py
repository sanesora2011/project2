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
    allow_credentials=False,  # 开发阶段设为 False，生产环境使用具体域名
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.api.upload import router as upload_router
from app.api.items import router as items_router
from app.api.categories import router as categories_router
from app.api.tags import router as tags_router
from app.api.search import router as search_router
from app.api.semantic_search import router as semantic_search_router
from app.api.export import router as export_router
from app.ws.progress import router as ws_router

app.include_router(upload_router)
app.include_router(items_router)
app.include_router(categories_router)
app.include_router(tags_router)
app.include_router(search_router)
app.include_router(semantic_search_router)
app.include_router(export_router)
app.include_router(ws_router)


@app.get("/health")
async def health_check():
    """健康检查端点。"""
    return {"status": "ok", "version": "0.1.0"}
