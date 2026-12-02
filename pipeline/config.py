"""Pipeline service configuration."""
import os
from dataclasses import dataclass
from dotenv import load_dotenv
load_dotenv()

@dataclass
class PipelineConfig:
    kafka_bootstrap: str = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
    kafka_topic: str = os.getenv("KAFKA_TOPIC_TELEMETRY", "aeropulse.telemetry")
    kafka_group: str = os.getenv("KAFKA_CONSUMER_GROUP", "pipeline-consumer")
    db_host: str = os.getenv("TIMESCALE_HOST", "localhost")
    db_port: int = int(os.getenv("TIMESCALE_PORT", "5432"))
    db_name: str = os.getenv("TIMESCALE_DB", "aeropulse")
    db_user: str = os.getenv("TIMESCALE_USER", "aeropulse")
    db_password: str = os.getenv("TIMESCALE_PASSWORD", "aeropulse_secret_2024")
    batch_size: int = 500
