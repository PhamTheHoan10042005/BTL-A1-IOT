# FIT4110 Final Project — Team IoT Ingestion

**Nhóm:** A1 / Product A  
**Service phụ trách:** IoT Ingestion  
**Nhiệm vụ:** nhận dữ liệu IoT raw, xử lý thành event sạch và chuyển cho Core Business + Analytics.

## 1. Mục tiêu

Service nhận dữ liệu cảm biến raw từ HiveMQ topic:

```text
smart-campus/raw/iot/environment
```

Sau đó xử lý theo chuỗi:

```text
Subscribe raw event
→ Validate schema
→ Đọc device_registry.csv
→ Normalize dữ liệu
→ Classify status/alert_level/reason
→ Lưu DB
→ Publish processed event sang smart-campus/events/sensor
→ Core Business + Analytics sử dụng
```

Service **không dùng** `scenario_hint_for_teacher` để phân loại. Field này chỉ được bỏ qua trong xử lý nghiệp vụ.

## 2. Quy tắc phân loại

| Trường hợp | Điều kiện | status | alert_level | reason |
|---|---|---|---|---|
| Thiết bị lạ | `device_id` không có trong `device_registry.csv` | `invalid_device` | `high` | `device_not_registered` |
| Lỗi cảm biến | `temperature_c = null` hoặc `humidity_percent = null` | `sensor_error` | `medium` | `missing_sensor_value` |
| Nguy hiểm | `temperature_c >= 40` | `danger` | `high` | `temperature_too_high` |
| Nguy hiểm | `co2_ppm >= 1800` | `danger` | `high` | `co2_too_high` |
| Nguy hiểm | `smoke_ppm >= 1.0` | `danger` | `high` | `smoke_detected` |
| Cảnh báo | `temperature_c >= 35` | `warning` | `medium` | `temperature_warning` |
| Cảnh báo | `humidity_percent >= 85` | `warning` | `medium` | `humidity_too_high` |
| Cảnh báo | `co2_ppm >= 1200` | `warning` | `medium` | `co2_warning` |
| Cảnh báo | `smoke_ppm >= 0.5` | `warning` | `medium` | `smoke_warning` |
| Cảnh báo | `battery_percent < 20` | `warning` | `medium` | `low_battery` |
| Bình thường | Không rơi vào các trường hợp trên | `normal` | `none` | `environment_normal` |

## 3. API chính

| Method | Path | Ý nghĩa |
|---|---|---|
| GET | `/health` | Kiểm tra API, DB, topic MQTT |
| GET | `/devices` | Xem danh sách thiết bị hợp lệ |
| POST | `/ingest/test` | Gửi raw IoT payload để test xử lý như MQTT worker |
| GET | `/events/latest` | Xem processed events mới nhất |
| GET | `/events/{event_id}` | Xem chi tiết event |

Các endpoint trừ `/health` cần header:

```text
Authorization: Bearer local-dev-token
```

## 4. Chạy local không dùng Docker

```bash
python -m venv .venv
pip install -r requirements.txt
copy .env.example .env
uvicorn iot_app.main:app --app-dir src --host 0.0.0.0 --port 8000
```

Test nhanh:

```bash
curl http://localhost:8000/health
python scripts/send_sample_raw_event.py --scenario normal
python scripts/send_sample_raw_event.py --scenario high_temperature
python scripts/send_sample_raw_event.py --scenario unknown_device
```

## 5. Chạy Docker Compose

```bash
copy .env.example .env
docker network create class-net
docker compose up -d --build
docker compose logs -f worker
```

Sửa `.env` để điền MQTT password thật. Không commit `.env`.

## 6. Kết nối Core và Analytics

Cách khuyến nghị theo đề IoT:

```text
Core Business subscribe MQTT topic: smart-campus/events/sensor
Analytics subscribe MQTT topic: smart-campus/events/sensor
```

Nếu nhóm Core hoặc Analytics yêu cầu HTTP REST, bật trong `.env`:

```text
FORWARD_HTTP_ENABLED=true
CORE_ENDPOINT_URL=http://<core-host>:<port>/<path>
ANALYTICS_ENDPOINT_URL=http://<analytics-host>:<port>/<path>
```

## 7. Chạy Postman/Newman

```bash
npm install
npm run test:compose
```

Collection nằm tại:

```text
postman/collections/FIT4110_iot_final.postman_collection.json
postman/environments/FIT4110_iot_local.postman_environment.json
```

## 8. Artefact nộp bài

```text
README.md
RUN_COMPOSE.md
Dockerfile
docker-compose.yml
.env.example
device_registry.csv
contracts/iot-ingestion.openapi.yaml
src/iot_app/main.py
src/iot_app/mqtt_worker.py
src/iot_app/processing.py
postman/collections/FIT4110_iot_final.postman_collection.json
postman/environments/FIT4110_iot_local.postman_environment.json
checklists/readiness-checklist.md
reports/README.md
```

---

## Cập nhật theo file IoTIngestion_README của giảng viên

Simulator của giảng viên publish live lên `smart-campus/raw/iot/environment`. Worker IoT subscribe topic này, xử lý raw event, rồi publish processed event sang `smart-campus/events/sensor` để Core Business và Analytics cùng subscribe.

Kiểm tra live MQTT:

```bash
python scripts/subscribe_mqtt_topic.py --topic smart-campus/raw/iot/environment
python scripts/subscribe_mqtt_topic.py --topic smart-campus/events/sensor
```

File contract gửi cho Core/Analytics: `docs/message-contract-for-core-analytics.md`.

Checklist demo buổi 6: `evidence/buoi-06/checklist-live-demo.md`.
