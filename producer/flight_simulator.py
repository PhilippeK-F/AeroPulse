"""Physics-based flight telemetry simulator."""
import time
from dataclasses import dataclass
from datetime import datetime, timezone
import numpy as np
from producer.config import ProducerConfig

@dataclass
class TelemetryFrame:
    flight_id: str
    event_time: datetime
    altitude_m: float
    speed_kmh: float
    temperature_c: float
    pressure_hpa: float
    heading_deg: float
    vertical_speed_ms: float
    sensor_status: str = "OK"

class FlightSimulator:
    PHASES = ["taxi", "takeoff", "climb", "cruise", "descent", "landing"]
    PHASE_DURATION = 60.0

    def __init__(self, config):
        self.config = config
        self.rng = np.random.default_rng(config.seed)
        self.flights = [
            {"id": "FL" + str(i).zfill(4), "phase_idx": i % 6, "t_phase": 0.0}
            for i in range(config.num_flights)
        ]

    def _phase_values(self, phase, t):
        if phase == "cruise":
            return 10500 + self.rng.normal(0, 30), 850 + self.rng.normal(0, 8), -55 + self.rng.normal(0, 1.5), 220 + self.rng.normal(0, 2), self.rng.normal(0, 0.3)
        if phase == "climb":
            alt = 3000 + t * 120
            return min(alt, 10500), 600 + t * 4, -20 + self.rng.normal(0, 2), 700 + self.rng.normal(0, 4), 12 + self.rng.normal(0, 0.8)
        if phase == "descent":
            alt = max(10500 - t * 120, 500)
            return alt, 800 - t * 4, -10 + self.rng.normal(0, 2), 700 + self.rng.normal(0, 4), -11 + self.rng.normal(0, 0.8)
        if phase == "takeoff":
            return 500 + t * 80, 250 + t * 12, 15 + self.rng.normal(0, 2), 1000 + self.rng.normal(0, 3), 8 + self.rng.normal(0, 0.5)
        if phase == "landing":
            return max(500 - t * 40, 0), max(250 - t * 4, 0), 18 + self.rng.normal(0, 2), 1013 + self.rng.normal(0, 2), -3 + self.rng.normal(0, 0.3)
        return 0 + self.rng.normal(0, 1), 40 + self.rng.normal(0, 3), 20 + self.rng.normal(0, 1), 1013 + self.rng.normal(0, 1), 0.0

    def _generate_frame(self, flight):
        phase = self.PHASES[flight["phase_idx"] % 6]
        alt, spd, temp, pres, vs = self._phase_values(phase, flight["t_phase"])
        return TelemetryFrame(
            flight_id=flight["id"],
            event_time=datetime.now(timezone.utc),
            altitude_m=round(max(alt, 0), 1),
            speed_kmh=round(max(spd, 0), 1),
            temperature_c=round(temp, 2),
            pressure_hpa=round(pres, 2),
            heading_deg=round(self.rng.uniform(0, 360), 1),
            vertical_speed_ms=round(vs, 2),
        )

    def run(self, publisher):
        dt = 1.0 / self.config.msg_rate_hz
        while True:
            for flight in self.flights:
                frame = self._generate_frame(flight)
                publisher.publish(frame)
                flight["t_phase"] += dt
                if flight["t_phase"] >= self.PHASE_DURATION:
                    flight["t_phase"] = 0.0
                    flight["phase_idx"] = (flight["phase_idx"] + 1) % 6
            time.sleep(dt)
