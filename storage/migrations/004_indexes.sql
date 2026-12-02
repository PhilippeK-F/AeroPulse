CREATE INDEX IF NOT EXISTS idx_telemetry_flight_time ON telemetry_raw (flight_id, event_time DESC);
