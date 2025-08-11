# test_client.py
import asyncio
import json
import random
import websockets
import logging
from enum import Enum, auto

# 配置日志，使其更具可读性
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(name)-18s | %(levelname)-7s | %(message)s'
)


# 客户端状态枚举
class ClientState(Enum):
    PREPARING = auto()
    STARTED = auto()
    ENDED = auto()


class DrillClient:
    """模拟一个参与演练的客户端"""

    def __init__(self, task_id: int, client_type: str, game_id: str, camp: str, nick_name: str):
        self.uri = f"ws://localhost:8012/api/v1/drill/ws/{task_id}?client_type={client_type}&game_id={game_id}&camp={camp}&nick_name={nick_name}"
        self.game_id = game_id
        self.camp = camp
        self.state = ClientState.PREPARING
        self.logger = logging.getLogger(f"Client-{self.game_id}")
        self.websocket = None
        self.received_comment_ids = []

    async def connect(self):
        """建立WebSocket连接"""
        try:
            self.websocket = await websockets.connect(self.uri)
            self.logger.info(f"Successfully connected to the server.")
        except Exception as e:
            self.logger.error(f"Failed to connect: {e}")
            self.state = ClientState.ENDED

    async def listen(self):
        """持续监听来自服务端的消息"""
        while self.state != ClientState.ENDED:
            try:
                message_str = await self.websocket.recv()
                message = json.loads(message_str)
                self.logger.info(f"<<< Received: {json.dumps(message, indent=2, ensure_ascii=False)}")
                await self.handle_message(message)
            except websockets.exceptions.ConnectionClosed as e:
                self.logger.warning(f"Connection closed by server (Code: {e.code}, Reason: {e.reason}).")
                self.state = ClientState.ENDED
                break
            except Exception as e:
                self.logger.error(f"An error occurred while listening: {e}")
                self.state = ClientState.ENDED
                break

    async def handle_message(self, message: dict):
        """根据消息类型处理消息"""
        msg_type = message.get("type")
        msg_content = message.get("message")

        if msg_type == "system":
            if msg_content == "start":
                self.logger.info("!!! Drill has STARTED! Begin sending actions. !!!")
                self.state = ClientState.STARTED
            elif msg_content == "end":
                self.logger.info("--- Drill has ENDED. Stopping all activities. ---")
                self.state = ClientState.ENDED

        elif msg_type == "comment":
            if msg_content and 'id' in msg_content:
                comment_id = msg_content['id']
                if comment_id not in self.received_comment_ids:
                    self.received_comment_ids.append(comment_id)

        elif msg_type == "scores_updated":
            if msg_content and 'comment_id' in msg_content:
                self.logger.info(f"$$$ SCORE UPDATE for comment_id {msg_content['comment_id']} received.")

    async def send_actions(self):
        """在演练开始后，随机发送评论或点赞"""
        while self.state != ClientState.ENDED:
            if self.state == ClientState.STARTED:
                # 随机间隔3-8秒发送一次
                await asyncio.sleep(random.uniform(3, 8))
                action_type = random.choice(["comment", "comment", "like"])  # 增加评论的概率

                if action_type == "comment":
                    comment_msg = {
                        "type": "comment",
                        "message": f"这是一条来自 {self.game_id} 的随机评论，观点是... {random.randint(1, 100)}",
                        "parent_id": 0,
                        "game_id": self.game_id,
                        "camp": self.camp
                    }
                    await self.send_json(comment_msg)

                elif action_type == "like" and self.received_comment_ids:
                    comment_to_like = random.choice(self.received_comment_ids)
                    like_msg = {"type": "like", "comment_id": comment_to_like}
                    await self.send_json(like_msg)
            else:
                await asyncio.sleep(1)
        self.logger.info("Action sender stopped.")

    async def send_json(self, data: dict):
        """发送JSON消息到服务端"""
        if self.websocket and self.state != ClientState.ENDED:
            try:
                await self.websocket.send(json.dumps(data))
                self.logger.info(f">>> Sent: {data}")
            except websockets.exceptions.ConnectionClosed:
                self.logger.warning("Could not send message, connection is closed.")
                self.state = ClientState.ENDED

    async def run(self):
        """启动客户端的主逻辑"""
        await self.connect()
        if self.state != ClientState.ENDED:
            listener_task = asyncio.create_task(self.listen())
            sender_task = asyncio.create_task(self.send_actions())
            await asyncio.gather(listener_task, sender_task)

        if self.websocket and not self.websocket.closed:
            await self.websocket.close()
        self.logger.info("Client has shut down.")


async def main():
    """主函数，用于配置和启动一个或多个客户端"""
    print("--- Starting Drill Test Clients ---")
    print("--- Press CTRL+C to stop all clients ---")

    clients_to_run = [
        DrillClient(task_id=1, client_type="mobile", game_id="2", camp="red",nick_name="幸运的猎豹760"),
        DrillClient(task_id=1, client_type="mobile", game_id="3", camp="blue", nick_name="无畏的猎豹481"),
    ]

    tasks = [asyncio.create_task(client.run()) for client in clients_to_run]
    await asyncio.gather(*tasks)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nInterrupted by user. Shutting down all clients.")