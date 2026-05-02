import aio_pika
import os
import json
from aio_pika.abc import AbstractIncomingMessage


class RabbitMQClient:
    def __init__(self):
        self.user = os.getenv('RABBITMQ_USER')
        self.password = os.getenv('RABBITMQ_PASS')
        self.host = os.getenv('RABBITMQ_HOST', 'localhost')
        self.port = int(os.getenv('RABBITMQ_PORT', '5672'))
        self.vhost = os.getenv('RABBITMQ_VHOST', '/')
        self.queue_name = 'output_google_sheets.queue'
        self.sys_error_queue = os.getenv('SYS_ERROR_QUEUE', 'sys_error.queue')
        self.sys_error_exchange = os.getenv('SYS_ERROR_EXCHANGE', '')
        self.sys_error_routing_key = os.getenv('SYS_ERROR_ROUTING_KEY', self.sys_error_queue)
        self.connection = None
        self.channel = None
        self.queue = None

    async def connect(self):
        self.connection = await aio_pika.connect_robust(
            host=self.host,
            port=self.port,
            login=self.user,
            password=self.password,
            virtualhost=self.vhost,
        )
        self.channel = await self.connection.channel()
        self.queue = await self.channel.get_queue(self.queue_name)

    async def get_message(self, timeout: float = 1.0) -> AbstractIncomingMessage | None:
        if self.queue is None:
            return None
        return await self.queue.get(timeout=timeout, fail=False)

    @staticmethod
    def parse_message(message: AbstractIncomingMessage) -> dict:
        return json.loads(message.body.decode('utf-8'))

    async def close(self):
        if self.channel and not self.channel.is_closed:
            await self.channel.close()
        if self.connection and not self.connection.is_closed:
            await self.connection.close()

    async def send_sys_error(self, message: str):
        if self.channel is None or self.channel.is_closed:
            raise RuntimeError('RabbitMQ channel is not available for sys error publishing')

        payload = {
            'type': 'output_google_sheets',
            'text': message,
        }
        amqp_message = aio_pika.Message(
            body=json.dumps(payload, ensure_ascii=False).encode('utf-8'),
            content_type='application/json',
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        )

        if self.sys_error_exchange:
            exchange = await self.channel.get_exchange(self.sys_error_exchange)
            await exchange.publish(amqp_message, routing_key=self.sys_error_routing_key)
        else:
            await self.channel.default_exchange.publish(
                amqp_message,
                routing_key=self.sys_error_queue,
            )