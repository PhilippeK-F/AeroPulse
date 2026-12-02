"""Pipeline: Kafka to TimescaleDB."""
import structlog
from pipeline.timescale_writer import TimescaleWriter
from pipeline.stream_processor import StreamProcessor
from pipeline.config import PipelineConfig

logger = structlog.get_logger()

def main():
    config = PipelineConfig()
    writer = TimescaleWriter(config)
    processor = StreamProcessor(config, writer)
    logger.info("pipeline.start", topic=config.kafka_topic)
    processor.run()

if __name__ == "__main__":
    main()
