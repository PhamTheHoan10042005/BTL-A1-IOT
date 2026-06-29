from __future__ import annotations
import argparse, json, os, ssl
from datetime import datetime
from typing import Any
from dotenv import load_dotenv
from paho.mqtt import client as mqtt

load_dotenv()

def pretty(payload: bytes) -> str:
    text = payload.decode("utf-8", errors="replace")
    try:
        return json.dumps(json.loads(text), ensure_ascii=False, indent=2)
    except json.JSONDecodeError:
        return text

def on_connect(client: mqtt.Client, userdata: Any, flags: Any, reason_code: Any, properties: Any = None) -> None:
    topic = userdata["topic"]
    print(f"Connected: {reason_code}; subscribing {topic}", flush=True)
    client.subscribe(topic, qos=1)

def on_message(client: mqtt.Client, userdata: Any, message: mqtt.MQTTMessage) -> None:
    print("-" * 80)
    print(f"Time:  {datetime.now().isoformat(timespec='seconds')}")
    print(f"Topic: {message.topic}")
    print(pretty(message.payload), flush=True)

def main() -> int:
    parser = argparse.ArgumentParser(description="Subscribe MQTT topic va in payload nhan duoc.")
    parser.add_argument("--host", default=os.getenv("MQTT_HOST", "localhost"))
    parser.add_argument("--port", type=int, default=int(os.getenv("MQTT_PORT", "1883")))
    parser.add_argument("--username", default=os.getenv("MQTT_USERNAME"))
    parser.add_argument("--password", default=os.getenv("MQTT_PASSWORD"))
    parser.add_argument("--tls", action="store_true", default=os.getenv("MQTT_TLS", "false").lower() in {"1", "true", "yes"})
    parser.add_argument("--topic", default=os.getenv("MQTT_OUTPUT_TOPIC", "smart-campus/events/sensor"))
    parser.add_argument("--client-id", default=os.getenv("MQTT_DEBUG_CLIENT_ID", "team-iot-debug-subscriber"))
    args = parser.parse_args()
    client = mqtt.Client(client_id=args.client_id, userdata={"topic": args.topic}, protocol=mqtt.MQTTv5)
    if args.username:
        client.username_pw_set(args.username, args.password)
    if args.tls:
        client.tls_set(tls_version=ssl.PROTOCOL_TLS_CLIENT)
    client.on_connect = on_connect
    client.on_message = on_message
    print(f"Connecting to {args.host}:{args.port}, tls={args.tls}, topic={args.topic}")
    client.connect(args.host, args.port, keepalive=60)
    client.loop_forever()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
