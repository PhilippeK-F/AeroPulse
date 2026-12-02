"""Message schema validation."""
import orjson

REQUIRED_FIELDS = {
    "flight_id", "event_time", "altitude_m", "speed_kmh",
    "temperature_c", "pressure_hpa", "heading_deg", "vertical_speed_ms",
}

def validate_message(payload):
    try:
        data = orjson.loads(payload)
        return REQUIRED_FIELDS.issubset(data.keys())
    except Exception:
        return False
