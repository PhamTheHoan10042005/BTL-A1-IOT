from __future__ import annotations

import json
import os
import signal
import ssl
import sys
import time
from typing import Any, Dict

from paho.mqtt import client as mqtt

from .http_forward import forward_to_http_consumers
from .processing import ProcessingError, build_processed_event, load_device_registry
from .storage import init_db, save_processed_event

SERVICE_NAME = os.getenv("SERVICE_NAME", "team-iot")
REGISTRY_PATH = os.getenv("DEVICE_REGISTRY_PATH", "device_registry.csv")
MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_USERNAME = os.getenv("MQTT_USERNAME") or None
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD") or None
MQTT_TLS = os.getenv("MQTT_TLS", "false").lower() in {"1", "true", "yes"}
MQTT_INPUT_TOPIC = os.getenv("MQTT_INPUT_TOPIC", "smart-campus/raw/iot/environment")
MQTT_OUTPUT_TOPIC = os.getenv("MQTT_OUTPUT_TOPIC", "smart-campus/events/sensor")
MQTT_CLIENT_ID = os.getenv("MQTT_CLIENT_ID", "team-iot-ingestion-worker")

_should_stop = False


def log(message: str, **kwargs: Any) -> None:
    data = {"message": message, **kwargs}
    print(json.dumps(data, ensure_ascii=False), flush=True)


def handle_raw_message(raw_payload: bytes, client: mqtt.Client) -> None:
    try:
        raw = json.loads(raw_payload.decode("utf-8"))
        registry = load_device_registry(REGISTRY_PATH)
        event = build_processed_event(raw, registry, source_service=SERVICE_NAME)
        save_processed_event(event)
        client.publish(MQTT_OUTPUT_TOPIC, json.dumps(event, ensure_ascii=False), qos=1)
        forward_results = forward_to_http_consumers(event)
        log(
            "processed_event_published",
            raw_event_id=event.get("raw_event_id"),
            event_id=event.get("event_id"),
            device_id=event.get("device_id"),
            status=event.get("status"),
            alert_level=event.get("alert_level"),
            output_topic=MQTT_OUTPUT_TOPIC,
            http_forward_results=forward_results,
        )
    except json.JSONDecodeError as exc:
        log("invalid_json_payload", error=str(exc), raw=raw_payload.decode("utf-8", errors="replace"))
    except ProcessingError as exc:
        log("processing_error", code=exc.code, detail=str(exc), details=exc.details)
    except Exception as exc:  # pragma: no cover - runtime guard for long-running worker
        log("unexpected_worker_error", error=f"{type(exc).__name__}: {exc}")


def on_connect(client: mqtt.Client, userdata: Any, flags: Any, reason_code: Any, properties: Any = None) -> None:
    log("mqtt_connected", reason_code=str(reason_code), input_topic=MQTT_INPUT_TOPIC, output_topic=MQTT_OUTPUT_TOPIC)
    client.subscribe(MQTT_INPUT_TOPIC, qos=1)


def on_message(client: mqtt.Client, userdata: Any, message: mqtt.MQTTMessage) -> None:
    log("raw_message_received", topic=message.topic, size=len(message.payload))
    handle_raw_message(message.payload, client)


def on_disconnect(client: mqtt.Client, userdata: Any, reason_code: Any, properties: Any = None) -> None:
    log("mqtt_disconnected", reason_code=str(reason_code))


def stop_handler(signum: int, frame: Any) -> None:
    global _should_stop
    _should_stop = True


def build_client() -> mqtt.Client:
    client = mqtt.Client(client_id=MQTT_CLIENT_ID, protocol=mqtt.MQTTv5)
    if MQTT_USERNAME:
        client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
    if MQTT_TLS:
        client.tls_set(tls_version=ssl.PROTOCOL_TLS_CLIENT)
    client.on_connect = on_connect
    client.on_message = on_message
    client.on_disconnect = on_disconnect
    return client


def main() -> int:
    signal.signal(signal.SIGTERM, stop_handler)
    signal.signal(signal.SIGINT, stop_handler)
    init_db()
    client = build_client()
    log("mqtt_worker_starting", host=MQTT_HOST, port=MQTT_PORT, tls=MQTT_TLS)
    client.connect(MQTT_HOST, MQTT_PORT, keepalive=60)
    client.loop_start()
    try:
        while not _should_stop:
            time.sleep(1)
    finally:
        client.loop_stop()
        client.disconnect()
        log("mqtt_worker_stopped")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
