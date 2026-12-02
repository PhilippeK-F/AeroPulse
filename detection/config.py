"""Detection service configuration."""
import os
from dataclasses import dataclass
from dotenv import load_dotenv
load_dotenv()

@dataclass
class DetectionConfig:
    kafka_bootstrap: str = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
    kafka_topic: str = os.getenv("KAFKA_TOPIC_TELEMETRY", "aeropulse.telemetry")
    kafka_alerts_topic: str = os.getenv("KAFKA_TOPIC_ALERTS", "aeropulse.alerts")
    zscore_threshold: float = float(os.getenv("DETECTION_ZSCORE_THRESHOLD", "4.0"))
    window_seconds: int = int(os.getenv("DETECTION_WINDOW_SECONDS", "60"))
    cooldown_seconds: int = int(os.getenv("DETECTION_COOLDOWN_SECONDS", "30"))
    model_path: str = os.getenv("DETECTION_MODEL_PATH", "detection/models/isolation_forest_v1.pkl")
