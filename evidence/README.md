# Evidence cần nộp

- Ảnh hoặc log `docker compose ps` cho thấy `api`, `worker`, `db` chạy.
- Ảnh hoặc log `/health` trả `200`.
- Ảnh hoặc log worker nhận raw event và publish processed event.
- Ảnh Core/Analytics nhận được event, hoặc biên bản xác nhận subscribe `smart-campus/events/sensor`.
- Newman report nếu chạy Postman collection.
