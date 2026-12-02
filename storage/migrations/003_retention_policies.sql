ALTER TABLE telemetry_raw SET (timescaledb.compress, timescaledb.compress_segmentby = 'flight_id');
SELECT add_compression_policy('telemetry_raw', INTERVAL '7 days');
SELECT add_retention_policy('telemetry_raw', INTERVAL '90 days');
