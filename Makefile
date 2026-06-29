install:
	python -m pip install -r requirements.txt

run-local:
	uvicorn iot_app.main:app --app-dir src --host 0.0.0.0 --port 8000

worker-local:
	python -m iot_app.mqtt_worker

compose-up:
	docker network inspect class-net >/dev/null 2>&1 || docker network create class-net
	docker compose up -d --build

compose-logs:
	docker compose logs -f

compose-down:
	docker compose down

compose-down-v:
	docker compose down -v

test-sample:
	python scripts/send_sample_raw_event.py --scenario normal
	python scripts/send_sample_raw_event.py --scenario high_temperature
	python scripts/send_sample_raw_event.py --scenario unknown_device
