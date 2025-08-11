# app/services/ws_manager.py
import asyncio
import json
from typing import Dict, List
from fastapi import WebSocket
from app.utils.custom_log import logger


class Connection:
    """用于存储每个WebSocket连接的详细信息"""

    def __init__(self, websocket: WebSocket, task_id: int, client_type: str, game_id: str, camp: str, nick_name: str):
        self.websocket = websocket
        self.task_id = task_id
        self.client_type = client_type
        self.game_id = game_id
        self.camp = camp
        self.nick_name = nick_name


class ConnectionManager:
    """管理所有活跃的WebSocket连接"""

    def __init__(self):
        self.active_connections: Dict[str, Connection] = {}

    async def connect(self, connection: Connection):
        """处理新的客户端连接"""
        await connection.websocket.accept()
        self.active_connections[connection.game_id] = connection
        logger.info(
            f"Client connected: game_id={connection.game_id}, task_id={connection.task_id}, camp={connection.camp}, nick_name='{connection.nick_name}'")
        # 新用户连接后，立即广播一次更新后的在线人数
        await self.broadcast_online_count(connection.task_id)

    async def disconnect(self, game_id: str):
        """处理客户端断开连接，并同步广播在线人数。"""
        connection = self.active_connections.pop(game_id, None)
        if connection:
            logger.info(f"Client disconnected: game_id={game_id}")
            # 用户断开后，也立即广播一次更新后的在线人数
            await self.broadcast_online_count(connection.task_id)

    async def broadcast_online_count(self, task_id: int):
        """计算指定任务的在线人数统计，并向该任务的所有客户端广播。"""
        counts = {"red": 0, "blue": 0, "neutral": 0, "total": 0}

        # 迭代副本以防在广播过程中列表变化
        connections_in_task = [conn for conn in self.active_connections.values() if conn.task_id == task_id]

        for conn in connections_in_task:
            if conn.camp in counts:
                counts[conn.camp] += 1
            counts["total"] += 1

        message = {"type": "online_stats", "message": counts}
        await self.broadcast_to_task(task_id, message)

    async def broadcast_to_task(self, task_id: int, message: dict):
        """向指定任务的所有客户端广播一条JSON消息，并健壮地处理和清理死连接。"""
        pretty_message = json.dumps(message, indent=2, ensure_ascii=False)
        logger.info(f"Broadcasting to task {task_id}:\n{pretty_message}")

        connections_to_broadcast = [
            conn for conn in self.active_connections.values() if conn.task_id == task_id
        ]

        if not connections_to_broadcast:
            logger.warning(f"No active clients found for task {task_id} to broadcast message.")
            return

        dead_connections_ids: List[str] = []

        for conn in connections_to_broadcast:
            try:
                await conn.websocket.send_json(message)
            except Exception as e:
                logger.warning(f"Failed to send to client {conn.game_id}. Marking for removal. Error: {e}")
                dead_connections_ids.append(conn.game_id)

        if dead_connections_ids:
            logger.info(f"Cleaning up {len(dead_connections_ids)} stale connections.")
            for game_id in dead_connections_ids:
                self.active_connections.pop(game_id, None)


ws_manager = ConnectionManager()