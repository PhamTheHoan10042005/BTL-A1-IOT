# Reports / Evidence - A1 IoT Ingestion

Thư mục này chứa minh chứng cho báo cáo bài tập lớn FIT4110 của nhóm A1 - IoT Ingestion.

## Minh chứng đã có

- `01-docker-compose-ps.png`: container `api`, `db`, `worker` đang chạy; `api` và `db` healthy.
- `02-health-api.png`: endpoint `/health` trả kết quả hoạt động qua port 8000.
- `03-devices-api.png`: endpoint `/devices` trả danh sách thiết bị hợp lệ từ `device_registry.csv`.
- `04-events-latest-api.png`: endpoint `/events/latest` trả processed sensor event đã lưu.
- `05-worker-logs-mqtt.txt`: log worker nhận raw MQTT event và publish processed event; có các trạng thái `normal`, `warning`, `danger`, `sensor_error`.
- `06-publish-high-temperature-a6.png`: A1 publish payload cảnh báo nhiệt độ cao cho A6 Core Business.
- `07-a6-core-confirm.png`: A6 xác nhận nhận event từ A1 và tạo Event `INVALID_DEVICE` thành công.
- `08-publish-analytics-test-events.png`: A1 publish nhiều kịch bản test cho A5 Analytics.
- `09-a5-analytics-confirm.txt`: phản hồi từ A5 xác nhận đã nhận `warning/danger`, lưu vào `iot_readings` và thêm cảnh báo vào `alert_events`.
- `local-test-evidence.txt`: bằng chứng kiểm thử local.
- `evidence-checklist.txt`: checklist tình trạng minh chứng.

## Có thể bổ sung thêm nếu cần

- Ảnh chụp đoạn chat hoặc dashboard của A5 Analytics, lưu thành `09-a5-analytics-confirm.png`.
- Ảnh chụp log worker rút gọn, lưu thành `05-worker-logs-mqtt.png`.
