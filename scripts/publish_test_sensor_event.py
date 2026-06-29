import json
import os
import ssl
from datetime import datetime, timezone

from dotenv import load_dotenv
from paho.mqtt import publish

load_dotenv()

MQTT_HOST = os.getenv("MQTT_HOST", "f6f78e87db4a4c189dd3d706745a5e93.s1.eu.hivemq.cloud")
MQTT_PORT = int(os.getenv("MQTT_PORT", "8883"))
MQTT_USERNAME = os.getenv("MQTT_USERNAME", "DVKN_IOT_2026")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")
MQTT_OUTPUT_TOPIC = os.getenv("MQTT_OUTPUT_TOPIC", "smart-campus/events/sensor")

if not MQTT_PASSWORD:
    raise RuntimeError("Missing MQTT_PASSWORD in .env")

payload = {
    "event_id": "sensor-test-a1-a6-high-temp-002",
    "event_type": "sensor.reading.processed",
    "source_service": "team-iot",
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "raw_event_id": "manual-test-a1-a6-high-temp-002",
    "device_id": "esp32-lab-a101",
    "location": "Lab A101",
    "temperature_c": 45,
    "humidity_percent": 68,
    "motion_detected": False,
    "light_lux": 420,
    "co2_ppm": 650,
    "smoke_ppm": 0.02,
    "battery_percent": 87,
    "status": "danger",
    "alert_level": "high",
    "reason": "temperature_too_high"
}

publish.single(
    topic=MQTT_OUTPUT_TOPIC,
    payload=json.dumps(payload, ensure_ascii=False),
    qos=1,
    retain=False,
    hostname=MQTT_HOST,
    port=MQTT_PORT,
    auth={
        "username": MQTT_USERNAME,
        "password": MQTT_PASSWORD
    },
    tls={
        "tls_version": ssl.PROTOCOL_TLS_CLIENT
    }
)

print("Published to:", MQTT_OUTPUT_TOPIC)
print(json.dumps(payload, indent=2, ensure_ascii=False))