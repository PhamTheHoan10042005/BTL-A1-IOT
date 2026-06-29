from __future__ import annotations

import json
import os
import sqlite3
from contextlib import contextmanager
from typing import Dict, Generator, List, Optional

try:
    import psycopg2
    import psycopg2.extras
except Exception:  # pragma: no cover - optional until PostgreSQL mode is used
    psycopg2 = None

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./iot_events.db")


def _is_postgres() -> bool:
    return DATABASE_URL.startswith("postgresql://") or DATABASE_URL.startswith("postgres://")


@contextmanager
def connection() -> Generator:
    if _is_postgres():
        if psycopg2 is None:
            raise RuntimeError("psycopg2-binary is required for PostgreSQL DATABASE_URL")
        conn = psycopg2.connect(DATABASE_URL)
        try:
            yield conn
        finally:
            conn.close()
    else:
        db_path = DATABASE_URL.replace("sqlite:///", "", 1)
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()


def init_db() -> None:
    with connection() as conn:
        cur = conn.cursor()
        if _is_postgres():
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS processed_events (
                    event_id TEXT PRIMARY KEY,
                    raw_event_id TEXT,
                    device_id TEXT NOT NULL,
                    location TEXT,
                    status TEXT NOT NULL,
                    alert_level TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    payload JSONB NOT NULL
                )
                """
            )
        else:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS processed_events (
                    event_id TEXT PRIMARY KEY,
                    raw_event_id TEXT,
                    device_id TEXT NOT NULL,
                    location TEXT,
                    status TEXT NOT NULL,
                    alert_level TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    payload TEXT NOT NULL
                )
                """
            )
        conn.commit()


def check_db_ready() -> bool:
    try:
        with connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
        return True
    except Exception:
        return False


def save_processed_event(event: Dict) -> None:
    init_db()
    payload = json.dumps(event, ensure_ascii=False)
    with connection() as conn:
        cur = conn.cursor()
        if _is_postgres():
            cur.execute(
                """
                INSERT INTO processed_events
                    (event_id, raw_event_id, device_id, location, status, alert_level, reason, timestamp, payload)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb)
                ON CONFLICT (event_id) DO NOTHING
                """,
                (
                    event["event_id"], event.get("raw_event_id"), event["device_id"], event.get("location"),
                    event["status"], event["alert_level"], event["reason"], event["timestamp"], payload,
                ),
            )
        else:
            cur.execute(
                """
                INSERT OR IGNORE INTO processed_events
                    (event_id, raw_event_id, device_id, location, status, alert_level, reason, timestamp, payload)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event["event_id"], event.get("raw_event_id"), event["device_id"], event.get("location"),
                    event["status"], event["alert_level"], event["reason"], event["timestamp"], payload,
                ),
            )
        conn.commit()


def latest_events(limit: int = 20, device_id: Optional[str] = None, status: Optional[str] = None) -> List[Dict]:
    init_db()
    where = []
    params: List = []
    if device_id:
        where.append("device_id = %s" if _is_postgres() else "device_id = ?")
        params.append(device_id)
    if status:
        where.append("status = %s" if _is_postgres() else "status = ?")
        params.append(status)
    sql = "SELECT payload FROM processed_events"
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY timestamp DESC LIMIT " + ("%s" if _is_postgres() else "?")
    params.append(limit)
    with connection() as conn:
        cur = conn.cursor()
        cur.execute(sql, params)
        rows = cur.fetchall()
    events = []
    for row in rows:
        payload = row[0] if not isinstance(row, sqlite3.Row) else row["payload"]
        events.append(payload if isinstance(payload, dict) else json.loads(payload))
    return events


def get_event(event_id: str) -> Optional[Dict]:
    init_db()
    sql = "SELECT payload FROM processed_events WHERE event_id = " + ("%s" if _is_postgres() else "?")
    with connection() as conn:
        cur = conn.cursor()
        cur.execute(sql, (event_id,))
        row = cur.fetchone()
    if not row:
        return None
    payload = row[0] if not isinstance(row, sqlite3.Row) else row["payload"]
    return payload if isinstance(payload, dict) else json.loads(payload)
