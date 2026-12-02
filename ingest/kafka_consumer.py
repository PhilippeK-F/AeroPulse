"""Kafka forwarder: validate and publish to telemetry topic."""
from confluent_kafka import Producer
from ingest.config import IngestConfig
from ingest.schema_validator import validate_message

class KafkaForwarder:
    def __init__(self, config):
        self.config = config
        self.producer = Producer({
            "bootstrap.servers": config.kafka_bootstrap,
            "linger.ms": 5,
            "batch.num.messages": 500,
            "compression.type": "lz4",
        })

    def forward(self, payload):
        if not validate_message(payload):
            return
        self.producer.produce(topic=self.config.kafka_topic, value=payload)
        self.producer.poll(0)

    def flush(self):
        self.producer.flush(timeout=10)
