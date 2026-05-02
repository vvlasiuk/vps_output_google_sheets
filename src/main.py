import asyncio
from rabbitmq_client import RabbitMQClient
from dispatcher import Dispatcher
from utils import log_error
from dotenv import load_dotenv

load_dotenv()

RETRY_DELAY_SECONDS = 5
POLL_DELAY_SECONDS = 1

async def main():
    while True:
        client = RabbitMQClient()
        try:
            await client.connect()
            dispatcher = Dispatcher(error_notifier=client.send_sys_error)
            while True:
                message = await client.get_message()
                if message is None:
                    await asyncio.sleep(POLL_DELAY_SECONDS)
                    continue

                try:
                    payload = client.parse_message(message)
                    await dispatcher.handle(payload)
                    # await message.ack()
                except Exception as message_error:
                    await message.reject(requeue=True)
                    log_error('MessageProcessingError', str(message_error))
                    
                await message.ack()
        except Exception as e:
            log_error('StartupError', str(e))
            await asyncio.sleep(RETRY_DELAY_SECONDS)
        finally:
            await client.close()

if __name__ == "__main__":
    asyncio.run(main())
