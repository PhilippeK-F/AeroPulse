"""Ingestion bridge: MQTT to Kafka."""
import structlog
from ingest.mqtt_subscriber import MQTTSubscriber
from ingest.kafka_consumer import KafkaForwarder
from ingest.config import IngestConfig

logger = structlog.get_logger()

def main():
    config = IngestConfig()
    forwarder = KafkaForwarder(config)
    subscriber = MQTTSubscriber(config, on_message=forwarder.forward)
    logger.info("ingest.start", broker=config.mqtt_host, topic=config.mqtt_topic)
    subscriber.run_forever()

if __name__ == "__main__":
    main()
