# RUN_COMPOSE.md — Chạy IoT Ingestion Final Project

## 1. Chuẩn bị

```bash
docker --version
docker compose version
node --version
npm --version
```

## 2. Tạo file môi trường

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

macOS/Linux:

```bash
cp .env.example .env
```

Sửa các biến quan trọng:

```text
AUTH_TOKEN=local-dev-token
MQTT_ENABLED=true
MQTT_HOST=f6f78e87db4a4c189dd3d706745a5e93.s1.eu.hivemq.cloud
MQTT_PORT=8883
MQTT_USERNAME=DVKN_IOT_2026
MQTT_PASSWORD=<mật khẩu giảng viên cấp>
MQTT_TLS=true
MQTT_INPUT_TOPIC=smart-campus/raw/iot/environment
MQTT_OUTPUT_TOPIC=smart-campus/events/sensor
```

Không commit file `.env`.

## 3. Tạo network chung lớp

```bash
docker network create class-net
```

Nếu báo network đã tồn tại thì bỏ qua.

## 4. Build và chạy stack

```bash
docker compose up -d --build
```

Kiểm tra container:

```bash
docker compose ps
docker compose logs -f worker
```

## 5. Kiểm tra API

```bash
curl http://localhost:8000/health
```

Test xử lý một raw event không cần MQTT:

```bash
python scripts/send_sample_raw_event.py --scenario high_temperature
```

Xem event đã xử lý:

```bash
curl -H "Authorization: Bearer local-dev-token" "http://localhost:8000/events/latest?limit=5"
```

## 6. Kiểm tra luồng MQTT

Worker sẽ subscribe:

```text
smart-campus/raw/iot/environment
```

Và publish processed event sang:

```text
smart-campus/events/sensor
```

Theo dõi log:

```bash
docker compose logs -f worker
```

Log đúng sẽ có dạng:

```json
{"message":"raw_message_received","topic":"smart-campus/raw/iot/environment"}
{"message":"processed_event_published","status":"danger","output_topic":"smart-campus/events/sensor"}
```

## 7. Gửi dữ liệu cho Core và Analytics

Ưu tiên để Core/Analytics subscribe topic:

```text
smart-campus/events/sensor
```

Nếu nhóm bạn kia yêu cầu REST endpoint, bật:

```text
FORWARD_HTTP_ENABLED=true
CORE_ENDPOINT_URL=http://<core-ip>:<port>/<endpoint>
ANALYTICS_ENDPOINT_URL=http://<analytics-ip>:<port>/<endpoint>
```

Sau đó restart:

```bash
docker compose up -d --build
```

## 8. Chạy Newman

```bash
npm install
npm run test:compose
```

Report sinh ra:

```text
reports/newman-compose.xml
```

## 9. Dừng stack

```bash
docker compose down
```

Xóa cả volume DB nếu muốn chạy lại từ đầu:

```bash
docker compose down -v
```
