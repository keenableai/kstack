"""Minimal Keenable Monitors client (stdlib only).

The published SDKs don't cover Monitors yet, so this calls the HTTP API:
https://docs.keenable.ai/products/monitors.md. Needs KEENABLE_API_KEY.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from typing import Any, Iterator


class MonitorsError(RuntimeError):
    def __init__(self, status: int, body: dict[str, Any]):
        self.status, self.body, self.code = status, body, body.get("code")
        super().__init__(f"HTTP {status} {self.code or ''}: {body.get('message') or body.get('error')}")


class Monitors:
    def __init__(self, api_key: str | None = None, base_url: str | None = None):
        self.api_key = api_key or os.environ.get("KEENABLE_API_KEY", "")
        if not self.api_key:
            raise SystemExit("Set KEENABLE_API_KEY. Monitors needs an API key: https://docs.keenable.ai/api-keys")
        base = base_url or os.environ.get("KEENABLE_API_URL", "https://api.keenable.ai")
        self.base = base.rstrip("/") + "/v1/monitors"

    def _call(self, method: str, path: str = "", body: dict | None = None, headers: dict | None = None) -> dict:
        data = json.dumps(body).encode() if body is not None else None
        h = {"X-API-Key": self.api_key, "Content-Type": "application/json", **(headers or {})}
        for attempt in range(4):
            req = urllib.request.Request(self.base + path, data=data, method=method, headers=h)
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    return json.loads(r.read() or b"{}")
            except urllib.error.HTTPError as e:
                payload = json.loads(e.read() or b"{}")
                retryable = e.code == 429 or e.code >= 500
                if retryable and attempt < 3:  # honour Retry-After, then back off
                    time.sleep(float(e.headers.get("Retry-After") or 2 ** attempt))
                    continue
                raise MonitorsError(e.code, payload) from None
        raise AssertionError("unreachable")

    def list(self) -> Iterator[dict]:
        cursor = None
        while True:
            page = self._call("GET", "?limit=100" + (f"&cursor={cursor}" if cursor else ""))
            yield from page.get("data", [])
            cursor = page.get("next_cursor")
            if not page.get("has_more") or not cursor:
                return

    def find(self, query: str) -> dict | None:
        """An active monitor with exactly this topic, so reruns don't create duplicates."""
        q = query.strip().lower()
        for m in self.list():
            if m["status"] == "active" and m["search"]["query"].strip().lower() == q:
                return m
        return None

    def create(self, query: str, name: str | None = None, search: dict | None = None, **fields: Any) -> dict:
        """fields: schedule, webhook, metadata, output_schema. search: include_domains, exclude_domains, max_results."""
        body = {"name": name or query, "search": {"query": query, **(search or {})}, **fields}
        key = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()[:32]
        return self._call("POST", "", body, {"Idempotency-Key": f"cookbook-{key}"})

    def find_or_create(self, query: str, **fields: Any) -> tuple[dict, bool]:
        existing = self.find(query)
        return (existing, False) if existing else (self.create(query, **fields), True)

    def hits(self, monitor_id: str, limit: int = 50, min_importance: int | None = None,
             stop_at: str | None = None) -> list[dict]:
        """Accepted pages, newest first, stopping at `stop_at` (the last id you processed)."""
        out, cursor = [], None
        while len(out) < limit:
            qs = f"?limit={min(100, limit - len(out))}"
            qs += f"&min_importance={min_importance}" if min_importance else ""
            qs += f"&cursor={cursor}" if cursor else ""
            page = self._call("GET", f"/{monitor_id}/hits{qs}")
            for hit in page.get("data", []):
                if hit["id"] == stop_at:
                    return out
                out.append(hit)
            cursor = page.get("next_cursor")
            if not page.get("has_more") or not cursor:
                break
        return out

    def update(self, monitor_id: str, **fields: Any) -> dict:
        return self._call("PATCH", f"/{monitor_id}", fields)

    def trigger(self, monitor_id: str) -> dict:
        return self._call("POST", f"/{monitor_id}/trigger")
