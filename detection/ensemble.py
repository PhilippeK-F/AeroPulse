"""Ensemble: rules + phase-aware stats + ML with weighted voting."""
import orjson
from confluent_kafka import Consumer
from detection.rules_engine import RulesEngine
from detection.statistical_detector import RollingZScoreDetector
from detection.ml_detector import MLAnomalyDetector
from detection.config import DetectionConfig

class EnsembleDetector:
    def __init__(self, config):
        self.config = config
        self.rules = RulesEngine()
        self.stats = RollingZScoreDetector(config.window_seconds, config.zscore_threshold)
        self.ml = MLAnomalyDetector(model_path=config.model_path)

    def _create_consumer(self):
        return Consumer({
            "bootstrap.servers": self.config.kafka_bootstrap,
            "group.id": "detection-consumer",
            "auto.offset.reset": "latest",
        })

    def run(self, alert_manager):
        consumer = self._create_consumer()
        consumer.subscribe([self.config.kafka_topic])
        while True:
            msg = consumer.poll(timeout=1.0)
            if msg is None or msg.error():
                continue
            frame = orjson.loads(msg.value())
            critical = [r for r in self.rules.evaluate(frame) if r.severity == "critical"]
            if critical:
                alert_manager.emit(frame, "rules", "critical", [r.message for r in critical])
                continue
            stats_flags = self.stats.check_frame(frame["flight_id"], frame)
            ml_anomaly, ml_score = self.ml.predict(frame)
            if stats_flags and ml_anomaly:
                alert_manager.emit(frame, "ensemble", "high", {"stats": stats_flags, "ml_score": ml_score})
            elif stats_flags:
                alert_manager.emit(frame, "stats", "medium", {"stats": stats_flags})
