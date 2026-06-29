import json
import os
import ssl
import time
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


def now():
    return datetime.now(timezone.utc).isoformat()


payloads = [
    {
        "event_id": "sensor-test-analytics-normal-001",
        "event_type": "sensor.reading.processed",
        "source_service": "team-iot",
        "timestamp": now(),
        "raw_event_id": "manual-analytics-normal-001",
        "device_id": "esp32-lab-a101",
        "location": "Lab A101",
        "temperature_c": 30.5,
        "humidity_percent": 65,
        "motion_detected": False,
        "light_lux": 420,
        "co2_ppm": 650,
        "smoke_ppm": 0.02,
        "battery_percent": 87,
        "status": "normal",
        "alert_level": "none",
        "reason": "environment_normal"
    },
    {
        "event_id": "sensor-test-analytics-warning-001",
        "event_type": "sensor.reading.processed",
        "source_service": "team-iot",
        "timestamp": now(),
        "raw_event_id": "manual-analytics-warning-001",
        "device_id": "esp32-lab-a102",
        "location": "Lab A102",
        "temperature_c": 36.5,
        "humidity_percent": 70,
        "motion_detected": False,
        "light_lux": 390,
        "co2_ppm": 900,
        "smoke_ppm": 0.03,
        "battery_percent": 80,
        "status": "warning",
        "alert_level": "medium",
        "reason": "temperature_high"
    },
    {
        "event_id": "sensor-test-analytics-danger-001",
        "event_type": "sensor.reading.processed",
        "source_service": "team-iot",
        "timestamp": now(),
        "raw_event_id": "manual-analytics-danger-001",
        "device_id": "esp32-hall-b201",
        "location": "Hall B201",
        "temperature_c": 45,
        "humidity_percent": 68,
        "motion_detected": False,
        "light_lux": 410,
        "co2_ppm": 650,
        "smoke_ppm": 0.02,
        "battery_percent": 87,
        "status": "danger",
        "alert_level": "high",
        "reason": "temperature_too_high"
    },
    {
        "event_id": "sensor-test-analytics-smoke-001",
        "event_type": "sensor.reading.processed",
        "source_service": "team-iot",
        "timestamp": now(),
        "raw_event_id": "manual-analytics-smoke-001",
        "device_id": "esp32-library-01",
        "location": "Library 01",
        "temperature_c": 32,
        "humidity_percent": 66,
        "motion_detected": True,
        "light_lux": 300,
        "co2_ppm": 800,
        "smoke_ppm": 1.2,
        "battery_percent": 75,
        "status": "danger",
        "alert_level": "high",
        "reason": "smoke_detected"
    },
    {
        "event_id": "sensor-test-analytics-low-battery-001",
        "event_type": "sensor.reading.processed",
        "source_service": "team-iot",
        "timestamp": now(),
        "raw_event_id": "manual-analytics-low-battery-001",
        "device_id": "esp32-gate-a",
        "location": "Main Gate A",
        "temperature_c": 31,
        "humidity_percent": 64,
        "motion_detected": False,
        "light_lux": 350,
        "co2_ppm": 700,
        "smoke_ppm": 0.02,
        "battery_percent": 12,
        "status": "warning",
        "alert_level": "medium",
        "reason": "low_battery"
    }
]

for payload in payloads:
    payload["timestamp"] = now()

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

    print("Published:", payload["event_id"], "|", payload["status"], "|", payload["reason"])
    time.sleep(1)

print("Done. Published all analytics test payloads to:", MQTT_OUTPUT_TOPIC)