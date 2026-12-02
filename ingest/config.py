"""Ingestion service configuration."""
import os
from dataclasses import dataclass
from dotenv import load_dotenv
load_dotenv()

@dataclass
class IngestConfig:
    mqtt_host: str = os.getenv("MQTT_BROKER_HOST", "localhost")
    mqtt_port: int = int(os.getenv("MQTT_BROKER_PORT", "1883"))
    mqtt_topic: str = os.getenv("MQTT_TOPIC_TELEMETRY", "flight/telemetry")
    mqtt_qos: int = int(os.getenv("MQTT_QOS", "1"))
    kafka_bootstrap: str = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
    kafka_topic: str = os.getenv("KAFKA_TOPIC_TELEMETRY", "aeropulse.telemetry")
