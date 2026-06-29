# Message Contract gửi cho Core Business và Analytics

Topic processed event:

```text
smart-campus/events/sensor
```

Event type:

```text
sensor.reading.processed
```

Core Business và Analytics chỉ cần subscribe topic này. Payload đã được IoT xử lý, không còn `scenario_hint_for_teacher`.

Payload chính gồm `event_id`, `event_type`, `source_service`, `timestamp`, `raw_event_id`, `device_id`, `location`, `temperature_c`, `humidity_percent`, `motion_detected`, `light_lux`, `co2_ppm`, `smoke_ppm`, `battery_percent`, `status`, `alert_level`, `reason`.

Các `status` có thể gặp: `normal`, `warning`, `danger`, `sensor_error`, `invalid_device`.
