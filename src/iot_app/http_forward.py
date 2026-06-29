from __future__ import annotations

import os
from typing import Dict, List

try:
    import requests
except Exception:  # pragma: no cover
    requests = None


def _post_json(name: str, url: str, payload: Dict, token: str | None = None) -> Dict:
    if not url:
        return {"name": name, "enabled": False, "ok": False, "detail": "url_empty"}
    if requests is None:
        return {"name": name, "enabled": True, "ok": False, "detail": "requests_not_installed"}
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=10)
        return {
            "name": name,
            "enabled": True,
            "ok": 200 <= response.status_code < 300,
            "status_code": response.status_code,
            "body": response.text[:300],
        }
    except requests.RequestException as exc:
        return {"name": name, "enabled": True, "ok": False, "detail": f"{type(exc).__name__}: {exc}"}


def forward_to_http_consumers(event: Dict) -> List[Dict]:
    if os.getenv("FORWARD_HTTP_ENABLED", "false").lower() not in {"1", "true", "yes"}:
        return []
    return [
        _post_json("core", os.getenv("CORE_ENDPOINT_URL", ""), event, os.getenv("CORE_AUTH_TOKEN") or None),
        _post_json("analytics", os.getenv("ANALYTICS_ENDPOINT_URL", ""), event, os.getenv("ANALYTICS_AUTH_TOKEN") or None),
    ]
