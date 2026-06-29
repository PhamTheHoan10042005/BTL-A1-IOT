import argparse
import json
import os
import ssl
from datetime import datetime, timezone

from paho.mqtt import client as mqtt


def main() -> int:
    parser = argparse.ArgumentParser(description="Publish one sample raw IoT event to MQTT input topic.")
    parser.add_argument("--host", default=os.getenv("MQTT_HOST", "localhost"))
    parser.add_argument("--port", type=int, default=int(os.getenv("MQTT_PORT", "1883")))
    parser.add_argument("--username", default=os.getenv("MQTT_USERNAME"))
    parser.add_argument("--password", default=os.getenv("MQTT_PASSWORD"))
    parser.add_argument("--tls", action="store_true", default=os.getenv("MQTT_TLS", "false").lower() == "true")
    parser.add_argument("--topic", default=os.getenv("MQTT_INPUT_TOPIC", "smart-campus/raw/iot/environment"))
    args = parser.parse_args()

    payload = {
        "event_id": "raw-iot-manual-001",
        "event_type": "iot.environment.sampled",
        "source_service": "manual-publisher",
        "device_id": "esp32-lab-a101",
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "location": "Lab A101",
        "temperature_c": 42.1,
        "humidity_percent": 71.2,
        "motion_detected": True,
        "light_lux": 390,
        "co2_ppm": 710,
        "smoke_ppm": 0.03,
        "battery_percent": 86,
        "scenario_hint_for_teacher": "high_temperature",
    }

    client = mqtt.Client(protocol=mqtt.MQTTv5)
    if args.username:
        client.username_pw_set(args.username, args.password)
    if args.tls:
        client.tls_set(tls_version=ssl.PROTOCOL_TLS_CLIENT)
    client.connect(args.host, args.port)
    client.loop_start()
    result = client.publish(args.topic, json.dumps(payload, ensure_ascii=False), qos=1)
    result.wait_for_publish(timeout=10)
    client.loop_stop()
    client.disconnect()
    print(f"Published to {args.topic}:")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
