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
