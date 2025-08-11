# app/api/v1/endpoints/ws.py
import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, status
from fastapi.concurrency import run_in_threadpool

from app.services.ws_manager import ws_manager, Connection
from app.services.drill_service import message_queue, task_states
from app.utils.custom_log import logger
from app.db.session import SessionLocal
from app.crud.crud_task import crud_task
from app.models.models import Task

router = APIRouter()


def get_task_sync(task_id: int) -> Task | None:
    """同步辅助函数，在线程池中安全地查询任务。"""
    try:
        with SessionLocal() as db:
            task = crud_task.get(db, id=task_id)
            if task:
                db.expunge(task)
            return task
    except Exception:
        logger.exception(f"Error in get_task_sync for task_id {task_id}")
        return None


@router.websocket("/ws/{task_id}")
async def websocket_endpoint(
        websocket: WebSocket,
        task_id: int,
        client_type: str = Query(..., description="客户端类型 (mobile, screen)"),
        game_id: str = Query(..., description="游戏角色ID，必须唯一"),
        camp: str = Query(..., description="阵营 (red, blue, neutral)"),
        nick_name: str = Query(..., description="用户昵称"),
):
    """
    WebSocket演练端点，处理客户端连接、消息收发和状态同步。
    - 状态码: 1(准备), 2(进行中), 3(结束), 4(暂停)
    """
    # 阶段一：连接验证
    task = await run_in_threadpool(get_task_sync, task_id)
    if not task:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION, reason="Task not found")
        return

    # 允许在准备(1)或暂停(4)阶段加入演练
    if task.task_state not in [1, 4]:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION,
                              reason=f"Task not in a joinable state (current: {task.task_state})")
        return

    if game_id in ws_manager.active_connections:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION, reason=f"Game ID '{game_id}' is already connected.")
        return

    connection = Connection(websocket, task_id, client_type, game_id, camp, nick_name)
    await ws_manager.connect(connection)

    try:
        # 主循环：被动接收消息
        while True:
            # 接收客户端消息
            data = await websocket.receive_json()

            # 在将消息放入队列前，快速检查任务是否处于可接收消息的状态
            current_task_state = task_states.get(task_id)
            if current_task_state == 2:  # 只有在进行中才处理
                await message_queue.put((data, connection))
            else:
                logger.warning(
                    f"Message from {game_id} dropped, task {task_id} is not in 'in-progress' state (state: {current_task_state}).")

    except WebSocketDisconnect as e:
        logger.info(f"WebSocket for game_id: {game_id} disconnected by client. Code: {e.code}, Reason: {e.reason}")
    except Exception:
        logger.exception(f"An unexpected error occurred in WebSocket for game_id {game_id}")
    finally:
        # 无论何种原因退出，都执行断开连接的清理逻辑
        await ws_manager.disconnect(game_id)