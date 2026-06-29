# Checklist minh chứng live demo Buổi 6

- [ ] `docker compose ps` có api, worker, db.
- [ ] `GET /health` trả 200.
- [ ] `GET /devices` đọc được 5 thiết bị từ device_registry.csv.
- [ ] Worker log có `raw_message_received`.
- [ ] Worker log có `processed_event_published`.
- [ ] Subscribe `smart-campus/events/sensor` nhận được processed event.
- [ ] Output có `status`, `alert_level`, `reason`.
- [ ] Output không có `scenario_hint_for_teacher`.
- [ ] `temperature_c >= 40` ra `danger/high/temperature_too_high`.
- [ ] Device lạ ra `invalid_device/high/device_not_registered`.
