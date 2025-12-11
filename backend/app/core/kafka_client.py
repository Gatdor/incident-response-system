# backend/app/core/kafka_client.py
from aiokafka import AIOKafkaProducer, AIOKafkaConsumer
import json
from app.core.config import settings

class KafkaProducerClient:
    def __init__(self, brokers: str = settings.KAFKA_BROKERS, topic: str = "incidents"):
        self.brokers = brokers
        self.topic = topic
        self.producer: AIOKafkaProducer | None = None

    async def start(self):
        self.producer = AIOKafkaProducer(bootstrap_servers=self.brokers)
        await self.producer.start()

    async def send(self, message: dict):
        if not self.producer:
            await self.start()
        await self.producer.send_and_wait(
            topic=self.topic,
            value=json.dumps(message).encode("utf-8")
        )

    async def stop(self):
        if self.producer:
            await self.producer.stop()


class KafkaConsumerClient:
    def __init__(self, brokers: str = settings.KAFKA_BROKERS, topic: str = "incidents", group_id: str = "default-group"):
        self.brokers = brokers
        self.topic = topic
        self.group_id = group_id
        self.consumer: AIOKafkaConsumer | None = None

    async def start(self):
        self.consumer = AIOKafkaConsumer(
            self.topic,
            bootstrap_servers=self.brokers,
            group_id=self.group_id,
            auto_offset_reset="latest",
            enable_auto_commit=True,
        )
        await self.consumer.start()

    async def consume(self):
        if not self.consumer:
            await self.start()
        async for msg in self.consumer:
            yield msg

    async def stop(self):
        if self.consumer:
            await self.consumer.stop()# backend/app/core/kafka_client.py
from aiokafka import AIOKafkaProducer, AIOKafkaConsumer
import json
from app.core.config import settings

class KafkaProducerClient:
    def __init__(self, brokers: str = settings.KAFKA_BROKERS, topic: str = "incidents"):
        self.brokers = brokers
        self.topic = topic
        self.producer: AIOKafkaProducer | None = None

    async def start(self):
        self.producer = AIOKafkaProducer(bootstrap_servers=self.brokers)
        await self.producer.start()

    async def send(self, message: dict):
        if not self.producer:
            await self.start()
        await self.producer.send_and_wait(
            topic=self.topic,
            value=json.dumps(message).encode("utf-8")
        )

    async def stop(self):
        if self.producer:
            await self.producer.stop()


class KafkaConsumerClient:
    def __init__(self, brokers: str = settings.KAFKA_BROKERS, topic: str = "incidents", group_id: str = "default-group"):
        self.brokers = brokers
        self.topic = topic
        self.group_id = group_id
        self.consumer: AIOKafkaConsumer | None = None

    async def start(self):
        self.consumer = AIOKafkaConsumer(
            self.topic,
            bootstrap_servers=self.brokers,
            group_id=self.group_id,
            auto_offset_reset="latest",
            enable_auto_commit=True,
        )
        await self.consumer.start()

    async def consume(self):
        if not self.consumer:
            await self.start()
        async for msg in self.consumer:
            yield msg

    async def stop(self):
        if self.consumer:
            await self.consumer.stop()