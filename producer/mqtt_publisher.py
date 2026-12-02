"""MQTT publisher for telemetry frames."""
import os
import orjson
import paho.mqtt.client as mqtt
from producer.flight_simulator import TelemetryFrame

class MQTTPublisher:
    def __init__(self):
        self.host = os.getenv("MQTT_BROKER_HOST", "localhost")
        self.port = int(os.getenv("MQTT_BROKER_PORT", "1883"))
        self.topic = os.getenv("MQTT_TOPIC_TELEMETRY", "flight/telemetry")
        self.qos = int(os.getenv("MQTT_QOS", "1"))
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self.client.connect(self.host, self.port, keepalive=60)
        self.client.loop_start()

    def publish(self, frame):
        payload = orjson.dumps({
            "flight_id": frame.flight_id,
            "event_time": frame.event_time.isoformat(),
            "altitude_m": frame.altitude_m,
            "speed_kmh": frame.speed_kmh,
            "temperature_c": frame.temperature_c,
            "pressure_hpa": frame.pressure_hpa,
            "heading_deg": frame.heading_deg,
            "vertical_speed_ms": frame.vertical_speed_ms,
            "sensor_status": frame.sensor_status,
        })
        self.client.publish(self.topic, payload, qos=self.qos)

    def close(self):
        self.client.loop_stop()
        self.client.disconnect()
