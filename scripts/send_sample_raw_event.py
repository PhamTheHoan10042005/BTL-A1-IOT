import argparse
import json
from datetime import datetime, timezone

import requests


def build_payload(scenario: str) -> dict:
    base = {
        "event_id": f"raw-iot-demo-{scenario}",
        "event_type": "iot.environment.sampled",
        "source_service": "manual-test",
        "device_id": "esp32-lab-a101",
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "location": "Lab A101",
        "temperature_c": 31.2,
        "humidity_percent": 68.5,
        "motion_detected": False,
        "light_lux": 420,
        "co2_ppm": 650,
        "smoke_ppm": 0.02,
        "battery_percent": 87,
        "scenario_hint_for_teacher": scenario,
    }
    if scenario == "high_temperature":
        base["temperature_c"] = 42.1
    elif scenario == "high_humidity":
        base["humidity_percent"] = 88.2
    elif scenario == "motion_detected":
        base["motion_detected"] = True
    elif scenario == "high_co2":
        base["co2_ppm"] = 1850
    elif scenario == "smoke_detected":
        base["smoke_ppm"] = 1.2
    elif scenario == "low_battery":
        base["battery_percent"] = 12
    elif scenario == "sensor_error":
        base["temperature_c"] = None
    elif scenario == "unknown_device":
        base["device_id"] = "esp32-unknown-01"
        base["location"] = "Unknown Area"
    return base


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://localhost:8000")
    parser.add_argument("--token", default="local-dev-token")
    parser.add_argument("--scenario", default="normal", choices=[
        "normal", "high_temperature", "high_humidity", "motion_detected", "high_co2", "smoke_detected", "low_battery", "sensor_error", "unknown_device"
    ])
    args = parser.parse_args()
    payload = build_payload(args.scenario)
    response = requests.post(
        f"{args.base_url}/ingest/test",
        json=payload,
        headers={"Authorization": f"Bearer {args.token}"},
        timeout=15,
    )
    print("REQUEST")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    print("STATUS", response.status_code)
    print(response.text)
    response.raise_for_status()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
