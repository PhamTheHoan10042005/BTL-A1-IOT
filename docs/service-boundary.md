# Service Boundary — IoT Ingestion

## Service

`team-iot / iot-ingestion`

## Actors

- Pi IoT Simulator hoặc thiết bị IoT môi trường.
- Core Business service.
- Analytics service.
- DevOps/Admin kiểm tra health, logs và readiness.

## Boundary

IoT Ingestion chịu trách nhiệm nhận raw sensor data, kiểm tra schema, chuẩn hóa, đối chiếu `device_registry.csv`, phân loại trạng thái môi trường và phát ra processed event.

IoT Ingestion không chịu trách nhiệm tạo alert cuối cùng, gửi notification hoặc vẽ dashboard. Core Business dùng event để kiểm tra policy/alert. Analytics dùng event để tổng hợp KPI.

## Input

MQTT topic:

```text
smart-campus/raw/iot/environment
```

Schema chính: `RawSensorEvent` trong `contracts/iot-ingestion.openapi.yaml`.

## Output

MQTT topic:

```text
smart-campus/events/sensor
```

Schema chính: `ProcessedSensorEvent` trong `contracts/iot-ingestion.openapi.yaml`.

## Dependency

| Consumer | Provider | Mục đích | Cơ chế |
|---|---|---|---|
| IoT Ingestion | Core Business | Publish processed sensor event để Core kiểm tra policy/alert | Queue async / MQTT |
| IoT Ingestion | Analytics | Publish telemetry sạch để Analytics aggregate KPI | Queue async / MQTT |

## Rule xử lý chính

- Không hard-code device list trong logic chính; đọc từ `device_registry.csv`.
- Không publish event sai schema nếu thiếu field bắt buộc.
- Không dùng `scenario_hint_for_teacher` để quyết định `status` hoặc `alert_level`.
- Không gửi `scenario_hint_for_teacher` sang Core/Analytics.
- `temperature_c >= 40`, `co2_ppm >= 1800`, hoặc `smoke_ppm >= 1.0` được phân loại `danger`.
- Thiết bị không có trong registry được phân loại `invalid_device`.
