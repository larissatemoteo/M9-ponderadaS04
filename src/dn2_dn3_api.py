"""In-memory API used to validate DN2 and DN3 business drivers."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any


@dataclass
class ApiResponse:
    status_code: int
    body: dict[str, Any]

    def json(self) -> dict[str, Any]:
        return self.body


class Dn2Dn3Api:
    """Minimal API behavior for business driver validation."""

    def __init__(self) -> None:
        self._valid_credentials: set[tuple[str, str]] = set()
        self._fiscal_items: list[dict[str, Any]] = []
        self._malicious_signatures = [
            "' or 1=1",
            "union select",
            "<script",
            "../",
            "drop table",
            " or ",
            "--",
            "/etc/passwd",
            "cat /etc/shadow",
        ]

    def seed(self, payload: dict[str, Any]) -> None:
        self._valid_credentials = {
            (item["account_key"], item["app_key"])
            for item in payload["valid_credentials"]
        }
        self._fiscal_items = list(payload["fiscal_items"])

    def get_health(self) -> ApiResponse:
        started_at = time.perf_counter()
        elapsed_ms = int((time.perf_counter() - started_at) * 1000)
        return ApiResponse(
            200,
            {
                "status": "ok",
                "latency_ms": elapsed_ms,
                "checked_at": int(time.time()),
            },
        )

    def get_feed(self, limit: int, offset: int) -> ApiResponse:
        if limit < 1 or limit > 500:
            return ApiResponse(422, {"detail": "limit must be between 1 and 500"})
        if offset < 0:
            return ApiResponse(422, {"detail": "offset must be >= 0"})

        page = self._fiscal_items[offset : offset + limit]
        public_page = [item for item in page if not item["sensitive"]]
        return ApiResponse(
            200,
            {
                "limit": limit,
                "offset": offset,
                "count": len(public_page),
                "items": public_page,
            },
        )

    def get_dados_fiscais(self, headers: dict[str, str] | None) -> ApiResponse:
        if headers is None:
            return ApiResponse(401, {"error": "unauthorized"})

        account_key = headers.get("account-key")
        app_key = headers.get("app-key")
        if not account_key or not app_key:
            return ApiResponse(401, {"error": "unauthorized"})

        if (account_key, app_key) not in self._valid_credentials:
            return ApiResponse(403, {"error": "forbidden"})

        return ApiResponse(
            200,
            {
                "items": self._fiscal_items[:50],
                "count": 50,
            },
        )

    def post_busca(self, payload: dict[str, Any] | None) -> ApiResponse:
        if payload is None or "query" not in payload:
            return ApiResponse(422, {"detail": "query is required"})

        query = str(payload["query"]).strip()
        lowered = query.lower()
        for signature in self._malicious_signatures:
            if signature in lowered:
                return ApiResponse(422, {"detail": "invalid query payload"})

        matched = [
            item
            for item in self._fiscal_items
            if query and query in item["invoice_number"]
        ][:20]
        return ApiResponse(
            200,
            {
                "items": matched,
                "count": len(matched),
            },
        )
