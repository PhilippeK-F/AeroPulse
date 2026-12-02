"""Anomaly detection service."""
import structlog
from detection.ensemble import EnsembleDetector
from detection.alert_manager import AlertManager
from detection.config import DetectionConfig

logger = structlog.get_logger()

def main():
    config = DetectionConfig()
    detector = EnsembleDetector(config)
    alert_mgr = AlertManager(config)
    logger.info("detection.start", zscore=config.zscore_threshold, window=config.window_seconds)
    detector.run(alert_mgr)

if __name__ == "__main__":
    main()
