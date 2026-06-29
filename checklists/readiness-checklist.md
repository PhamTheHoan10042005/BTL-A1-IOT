# Readiness Checklist — IoT Ingestion Final

| Mục | Trạng thái | Minh chứng gợi ý |
|---|---|---|
| DB sẵn sàng | [ ] | `docker compose ps`, `/health` trả `db_ready=true` |
| API sẵn sàng | [ ] | `curl http://localhost:8000/health` trả `200` |
| MQTT worker kết nối HiveMQ | [ ] | `docker compose logs -f worker` có `mqtt_connected` |
| Subscribe đúng input topic | [ ] | Log có `input_topic=smart-campus/raw/iot/environment` |
| Publish đúng output topic | [ ] | Log có `processed_event_published` và `output_topic=smart-campus/events/sensor` |
| Device registry được đọc từ file | [ ] | `GET /devices` trả danh sách từ `device_registry.csv` |
| Không dùng `scenario_hint_for_teacher` | [ ] | Test danger với `scenario_hint_for_teacher=normal` vẫn ra `danger` |
| ProblemDetails cho lỗi 4xx | [ ] | Request sai token trả `application/problem+json` |
| Postman/Newman pass | [ ] | `reports/newman-compose.xml` |
| Không commit secret thật | [ ] | `.env` nằm trong `.gitignore`; chỉ commit `.env.example` |
