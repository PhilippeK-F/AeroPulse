CREATE MATERIALIZED VIEW IF NOT EXISTS telemetry_1min WITH (timescaledb.continuous) AS
SELECT flight_id, time_bucket('1 minute', event_time) AS bucket,
  avg(altitude_m) AS avg_alt, max(altitude_m) AS max_alt,
  avg(temperature_c) AS avg_temp, max(temperature_c) AS max_temp,
  avg(speed_kmh) AS avg_speed, stddev(altitude_m) AS std_alt
FROM telemetry_raw GROUP BY flight_id, bucket;
