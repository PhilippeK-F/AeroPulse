CREATE TABLE IF NOT EXISTS alerts (
    id BIGSERIAL PRIMARY KEY,
    flight_id TEXT NOT NULL,
    event_time TIMESTAMPTZ NOT NULL,
    severity TEXT NOT NULL,
    source TEXT NOT NULL,
    details JSONB,
    created_at TIMESTAMPTZ DEFAULT now()
);
SELECT create_hypertable('alerts', 'event_time', chunk_time_interval => INTERVAL '1 day');
