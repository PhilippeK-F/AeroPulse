"""Producer configuration."""
from dataclasses import dataclass
from dotenv import load_dotenv
load_dotenv()

@dataclass
class ProducerConfig:
    num_flights: int = 50
    msg_rate_hz: int = 10
    scenario: str = "nominal"
    seed: int = 42
