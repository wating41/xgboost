"""Small Amap API client used by ingestion and feature jobs.

This module deliberately uses the Python standard library so the project can
start without dependency installation. It handles throttling and basic response
validation, while callers decide how to persist results.
"""

from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any


AMAP_BASE_URL = "https://restapi.amap.com/v3"


@dataclass(frozen=True)
class AmapClient:
    api_key: str
    request_interval_seconds: float = 0.25
    base_url: str = AMAP_BASE_URL

    def _get(self, path: str, params: dict[str, Any]) -> dict[str, Any]:
        merged = {"key": self.api_key, **params}
        query = urllib.parse.urlencode(merged)
        url = f"{self.base_url}/{path.lstrip('/')}?{query}"
        time.sleep(self.request_interval_seconds)
        with urllib.request.urlopen(url, timeout=20) as response:
            payload = response.read().decode("utf-8")
        data = json.loads(payload)
        if data.get("status") != "1":
            info = data.get("info") or "unknown error"
            raise RuntimeError(f"Amap API failed: {info}")
        return data

    def geocode(self, address: str, city: str | None = None) -> dict[str, Any]:
        params: dict[str, Any] = {"address": address}
        if city:
            params["city"] = city
        return self._get("geocode/geo", params)

    def place_text(
        self,
        keywords: str,
        city: str,
        page: int = 1,
        offset: int = 20,
        types: str | None = None,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {
            "keywords": keywords,
            "city": city,
            "citylimit": "true",
            "page": page,
            "offset": offset,
            "extensions": "all",
        }
        if types:
            params["types"] = types
        return self._get("place/text", params)

    def place_around(
        self,
        location: str,
        keywords: str,
        radius: int,
        page: int = 1,
        offset: int = 20,
        types: str | None = None,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {
            "location": location,
            "keywords": keywords,
            "radius": radius,
            "page": page,
            "offset": offset,
            "extensions": "all",
        }
        if types:
            params["types"] = types
        return self._get("place/around", params)

    def driving_route(self, origin: str, destination: str) -> dict[str, Any]:
        return self._get("direction/driving", {"origin": origin, "destination": destination})

