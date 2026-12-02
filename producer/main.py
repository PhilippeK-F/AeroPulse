"""Telemetry producer entry point."""
import structlog
from producer.flight_simulator import FlightSimulator
from producer.mqtt_publisher import MQTTPublisher
from producer.config import ProducerConfig

logger = structlog.get_logger()

def main():
    config = ProducerConfig()
    simulator = FlightSimulator(config)
    publisher = MQTTPublisher()
    logger.info("producer.start", flights=config.num_flights, rate=config.msg_rate_hz)
    simulator.run(publisher)

if __name__ == "__main__":
    main()
