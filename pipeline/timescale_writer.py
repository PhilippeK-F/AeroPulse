"""Async bulk writer to TimescaleDB hypertable."""
from datetime import datetime
import asyncpg
from pipeline.config import PipelineConfig

_PH = chr(36)
_VALUES = ", ".join(_PH + str(i) for i in range(1, 10))

INSERT_SQL = """
INSERT INTO telemetry_raw (
    flight_id, event_time, altitude_m, speed_kmh,
    temperature_c, pressure_hpa, heading_deg, vertical_speed_ms, sensor_status
) VALUES (""" + _VALUES + """)
ON CONFLICT (flight_id, event_time) DO UPDATE SET
    altitude_m = EXCLUDED.altitude_m,
    speed_kmh = EXCLUDED.speed_kmh,
    temperature_c = EXCLUDED.temperature_c,
    pressure_hpa = EXCLUDED.pressure_hpa,
    sensor_status = EXCLUDED.sensor_status
"""

class TimescaleWriter:
    def __init__(self, config):
        self.config = config
        self.pool = None

    async def connect(self):
        self.pool = await asyncpg.create_pool(
            host=self.config.db_host, port=self.config.db_port,
            database=self.config.db_name, user=self.config.db_user,
            password=self.config.db_password, min_size=5, max_size=20,
        )

    async def write_batch(self, records):
        rows = [
            (
                r["flight_id"],
                datetime.fromisoformat(r["event_time"]),
                r["altitude_m"], r["speed_kmh"], r["temperature_c"],
                r["pressure_hpa"], r["heading_deg"], r["vertical_speed_ms"],
                r.get("sensor_status", "OK"),
            )
            for r in records
        ]
        async with self.pool.acquire() as conn:
            await conn.executemany(INSERT_SQL, rows)
