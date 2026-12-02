"""MQTT subscriber with QoS 1."""
import paho.mqtt.client as mqtt
from ingest.config import IngestConfig

class MQTTSubscriber:
    def __init__(self, config, on_message):
        self.config = config
        self.on_message = on_message
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self.client.on_message = self._handle
        self.client.connect(config.mqtt_host, config.mqtt_port)
        self.client.subscribe(config.mqtt_topic, qos=config.mqtt_qos)

    def _handle(self, client, userdata, msg):
        self.on_message(msg.payload)

    def run_forever(self):
        self.client.loop_forever()
