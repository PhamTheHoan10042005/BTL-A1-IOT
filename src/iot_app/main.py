from __future__ import annotations

import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from .http_forward import forward_to_http_consumers
from .processing import ProcessingError, build_processed_event, load_device_registry
from .storage import check_db_ready, get_event, init_db, latest_events, save_processed_event

SERVICE_NAME = os.getenv("SERVICE_NAME", "iot-ingestion")
SERVICE_VERSION = os.getenv("SERVICE_VERSION", "1.0.0")
AUTH_TOKEN = os.getenv("AUTH_TOKEN", "local-dev-token")
REGISTRY_PATH = os.getenv("DEVICE_REGISTRY_PATH", "device_registry.csv")

app = FastAPI(
    title="FIT4110 Final - IoT Ingestion Service",
    version=SERVICE_VERSION,
    description="Nhận raw sensor data, validate/normalize/classify và publish processed event cho Core + Analytics.",
)


class ProblemDetails(BaseModel):
    type: str = "about:blank"
    title: str
    status: int = Field(..., ge=400, le=599)
    detail: str
    instance: Optional[str] = None
    errors: Optional[dict] = None


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    db_ready: bool
    mqtt_enabled: bool
    input_topic: str
    output_topic: str


class RawSensorEvent(BaseModel):
    event_id: str
    event_type: str = "iot.environment.sampled"
    source_service: Optional[str] = "pi-iot-simulator"
    device_id: str
    timestamp: str
    location: Optional[str] = "Unknown Area"
    temperature_c: Optional[float] = None
    humidity_percent: Optional[float] = None
    motion_detected: bool
    light_lux: Optional[float] = None
    co2_ppm: Optional[float] = None
    smoke_ppm: Optional[float] = None
    battery_percent: Optional[float] = None
    scenario_hint_for_teacher: Optional[str] = None


class ProcessedSensorEvent(BaseModel):
    event_id: str
    event_type: str
    source_service: str
    timestamp: str
    raw_event_id: str
    device_id: str
    location: str
    temperature_c: Optional[float]
    humidity_percent: Optional[float]
    motion_detected: bool
    light_lux: Optional[float]
    co2_ppm: Optional[float]
    smoke_ppm: Optional[float]
    battery_percent: Optional[float]
    status: str
    alert_level: str
    reason: str


def problem(status_code: int, title: str, detail: str, *, instance: str | None = None, errors: dict | None = None) -> dict:
    body = {
        "type": f"https://smart-campus.local/problems/{title.lower().replace(' ', '-')}",
        "title": title,
        "status": status_code,
        "detail": detail,
    }
    if instance:
        body["instance"] = instance
    if errors:
        body["errors"] = errors
    return body


def verify_bearer_token(authorization: Optional[str] = Header(default=None)) -> None:
    expected = f"Bearer {AUTH_TOKEN}"
    if authorization != expected:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=problem(401, "Unauthorized", "Missing or invalid bearer token"),
        )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    content = exc.detail if isinstance(exc.detail, dict) else problem(exc.status_code, "HTTP Error", str(exc.detail))
    content.setdefault("instance", request.url.path)
    return JSONResponse(status_code=exc.status_code, content=content, media_type="application/problem+json")


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    first = exc.errors()[0] if exc.errors() else {}
    loc = ".".join(str(x) for x in first.get("loc", []))
    msg = first.get("msg", "Validation error")
    return JSONResponse(
        status_code=422,
        content=problem(422, "Validation Error", f"{loc}: {msg}", instance=request.url.path, errors={"validation": exc.errors()}),
        media_type="application/problem+json",
    )


@app.on_event("startup")
def startup() -> None:
    # Cho DB vài giây sẵn sàng khi chạy trong Compose.
    for attempt in range(12):
        try:
            init_db()
            return
        except Exception:
            if attempt == 11:
                print("WARN: database is not ready; /health will report db_ready=false", file=sys.stderr)
                return
            time.sleep(2)


@app.get("/health", response_model=HealthResponse, tags=["system"])
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        service=SERVICE_NAME,
        version=SERVICE_VERSION,
        db_ready=check_db_ready(),
        mqtt_enabled=os.getenv("MQTT_ENABLED", "false").lower() in {"1", "true", "yes"},
        input_topic=os.getenv("MQTT_INPUT_TOPIC", "smart-campus/raw/iot/environment"),
        output_topic=os.getenv("MQTT_OUTPUT_TOPIC", "smart-campus/events/sensor"),
    )


@app.get("/devices", dependencies=[Depends(verify_bearer_token)], tags=["devices"])
def list_devices() -> Dict[str, List[Dict[str, str]]]:
    registry = load_device_registry(REGISTRY_PATH)
    return {"items": [vars(device) for device in registry.values()]}


@app.post("/ingest/test", response_model=ProcessedSensorEvent, dependencies=[Depends(verify_bearer_token)], tags=["ingestion"])
def ingest_test(payload: RawSensorEvent) -> Dict[str, Any]:
    registry = load_device_registry(REGISTRY_PATH)
    try:
        event = build_processed_event(payload.model_dump(), registry, source_service=SERVICE_NAME)
    except ProcessingError as exc:
        raise HTTPException(
            status_code=422,
            detail=problem(422, "Processing Error", str(exc), errors={"code": exc.code, **exc.details}),
        ) from exc

    save_processed_event(event)
    forward_results = forward_to_http_consumers(event)
    if forward_results:
        event["forward_results"] = forward_results
    return event


@app.get("/events/latest", dependencies=[Depends(verify_bearer_token)], tags=["events"])
def get_latest_events(
    limit: int = Query(default=20, ge=1, le=100),
    device_id: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
) -> Dict[str, List[Dict[str, Any]]]:
    return {"items": latest_events(limit=limit, device_id=device_id, status=status_filter)}


@app.get("/events/{event_id}", response_model=ProcessedSensorEvent, dependencies=[Depends(verify_bearer_token)], tags=["events"])
def get_event_by_id(event_id: str) -> Dict[str, Any]:
    event = get_event(event_id)
    if not event:
        raise HTTPException(status_code=404, detail=problem(404, "Not Found", f"Event {event_id} not found"))
    return event
