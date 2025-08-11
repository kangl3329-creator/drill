# app/services/rabbitmq_service.py
import pika
from app.core.config import settings
from app.utils.custom_log import logger


class RabbitMQService:
    def __init__(self, amqp_url: str):
        self.amqp_url = amqp_url
        self.connection = None
        self.channel = None

    def connect(self):
        try:
            params = pika.URLParameters(self.amqp_url)
            self.connection = pika.BlockingConnection(params)
            self.channel = self.connection.channel()
            logger.info("✅ RabbitMQ connection successful.")
        except pika.exceptions.AMQPConnectionError as e:
            logger.error(f"❌ RabbitMQ connection failed: {e}")
            # 在实际应用中，这里应该有重连逻辑

    def publish_message(self, exchange_name: str, routing_key: str, message: str):
        if not self.channel or self.channel.is_closed:
            self.connect()

        try:
            self.channel.basic_publish(
                exchange=exchange_name,
                routing_key=routing_key,
                body=message,
                properties=pika.BasicProperties(
                    delivery_mode=2,  # make message persistent
                )
            )
            logger.info(f"📤 Sent message to exchange '{exchange_name}' with key '{routing_key}'")
        except Exception as e:
            logger.error(f"❌ Failed to publish message: {e}")

    def close(self):
        if self.connection and self.connection.is_open:
            self.connection.close()
            logger.info("🔌 RabbitMQ connection closed.")


# 创建一个全局实例
rabbitmq_service = RabbitMQService(settings.RABBITMQ_URL)