# Hướng dẫn demo Buổi 6 — IoT Ingestion

## Luồng demo

```text
HiveMQ raw topic -> IoT Ingestion -> validate/normalize/classify -> smart-campus/events/sensor -> Core + Analytics
```

## Chạy service

```bash
cp .env.example .env
# Windows: Copy-Item .env.example .env
# Sửa MQTT_PASSWORD trong .env, không commit .env

docker network create class-net
docker compose up -d --build
docker compose logs -f worker
```

## Kiểm chứng raw topic từ simulator

```bash
python scripts/subscribe_mqtt_topic.py --topic smart-campus/raw/iot/environment
```

## Kiểm chứng output cho Core/Analytics

```bash
python scripts/subscribe_mqtt_topic.py --topic smart-campus/events/sensor
```

Output đúng phải có `status`, `alert_level`, `reason` và không có `scenario_hint_for_teacher`.
