"""Kafka consumer with batched writes and late event handling."""
import asyncio
import orjson
from datetime import datetime
from confluent_kafka import Consumer
from ingest.event_time_handler import EventTimeHandler
from pipeline.config import PipelineConfig
from pipeline.timescale_writer import TimescaleWriter

class StreamProcessor:
    def __init__(self, config, writer):
        self.config = config
        self.writer = writer
        self.event_handler = EventTimeHandler(max_lateness_seconds=5)
        self.buffer = []
        self.running = True

    def _create_consumer(self):
        return Consumer({
            "bootstrap.servers": self.config.kafka_bootstrap,
            "group.id": self.config.kafka_group,
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
            "fetch.min.bytes": 1024,
        })

    def run(self):
        consumer = self._create_consumer()
        consumer.subscribe([self.config.kafka_topic])
        loop = asyncio.new_event_loop()
        loop.run_until_complete(self.writer.connect())
        try:
            while self.running:
                msg = consumer.poll(timeout=1.0)
                if msg is None or msg.error():
                    continue
                data = orjson.loads(msg.value())
                event_time = datetime.fromisoformat(data["event_time"])
                if self.event_handler.is_late(event_time):
                    continue
                self.event_handler.update_watermark(event_time)
                self.buffer.append(data)
                if len(self.buffer) >= self.config.batch_size:
                    loop.run_until_complete(self.writer.write_batch(self.buffer))
                    self.buffer.clear()
                    consumer.commit()
        finally:
            if self.buffer:
                loop.run_until_complete(self.writer.write_batch(self.buffer))
            consumer.close()
