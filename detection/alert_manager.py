"""Alert deduplication, cooldown, and routing."""
import time
from dataclasses import dataclass
from detection.config import DetectionConfig

@dataclass
class Alert:
    flight_id: str
    timestamp: float
    severity: str
    source: str
    details: object
    dedup_key: str

class AlertManager:
    def __init__(self, config):
        self.config = config
        self.cooldown_map = {}

    def emit(self, frame, source, severity, details):
        dedup_key = frame["flight_id"] + ":" + source + ":" + severity
        last = self.cooldown_map.get(dedup_key, 0)
        if time.time() - last < self.config.cooldown_seconds:
            return
        self.cooldown_map[dedup_key] = time.time()
        alert = Alert(frame["flight_id"], time.time(), severity, source, details, dedup_key)
        print("[" + severity.upper() + "] " + alert.flight_id + " | " + source + " | " + str(details))
