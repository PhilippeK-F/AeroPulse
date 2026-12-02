CREATE TABLE IF NOT EXISTS telemetry_raw (
    flight_id TEXT NOT NULL,
    event_time TIMESTAMPTZ NOT NULL,
    altitude_m DOUBLE PRECISION,
    speed_kmh DOUBLE PRECISION,
    temperature_c DOUBLE PRECISION,
    pressure_hpa DOUBLE PRECISION,
    heading_deg DOUBLE PRECISION,
    vertical_speed_ms DOUBLE PRECISION,
    sensor_status TEXT DEFAULT 'OK',
    PRIMARY KEY (flight_id, event_time)
);
SELECT create_hypertable('telemetry_raw', 'event_time', chunk_time_interval => INTERVAL '1 hour');
