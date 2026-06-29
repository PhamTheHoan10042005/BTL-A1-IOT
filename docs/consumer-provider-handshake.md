# Consumer–Provider Handshake — IoT → Core/Analytics

## Bên gửi

- Service: `team-iot / iot-ingestion`
- Output MQTT topic: `smart-campus/events/sensor`
- Event type: `sensor.reading.processed`

## Bên nhận

- Core Business subscribe topic `smart-campus/events/sensor` để kiểm tra policy, tạo alert nếu `status = warning/danger`.
- Analytics subscribe topic `smart-campus/events/sensor` để tính KPI môi trường.

## Payload đã thống nhất

```json
{
  "event_id": "sensor-event-3fa85f64ab12",
  "event_type": "sensor.reading.processed",
  "source_service": "team-iot",
  "timestamp": "2026-06-07T14:30:11+07:00",
  "raw_event_id": "raw-iot-abc123",
  "device_id": "esp32-lab-a101",
  "location": "Lab A101",
  "temperature_c": 31.2,
  "humidity_percent": 68.5,
  "motion_detected": false,
  "light_lux": 420,
  "co2_ppm": 650,
  "smoke_ppm": 0.02,
  "battery_percent": 87,
  "status": "normal",
  "alert_level": "none",
  "reason": "environment_normal"
}
```

## Sign-off mẫu

| Bên | Người xác nhận | Trạng thái |
|---|---|---|
| IoT Ingestion | Phạm Thế Hoán | Đã gửi contract |
| Core Business | Đại diện nhóm Core | Chờ xác nhận |
| Analytics | Đại diện nhóm Analytics | Chờ xác nhận |
