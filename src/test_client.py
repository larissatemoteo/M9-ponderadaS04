"""Simple test client for in-memory API routes."""

from __future__ import annotations

from urllib.parse import parse_qs, urlparse

from src.dn2_dn3_api import ApiResponse, Dn2Dn3Api


class ApiTestClient:
    def __init__(self, api: Dn2Dn3Api):
        self.api = api

    def get(self, url: str, headers: dict[str, str] | None = None) -> ApiResponse:
        parsed = urlparse(url)
        query = parse_qs(parsed.query)
        path = parsed.path

        if path == "/health":
            return self.api.get_health()

        if path == "/feed":
            limit = int(query.get("limit", ["20"])[0])
            offset = int(query.get("offset", ["0"])[0])
            return self.api.get_feed(limit=limit, offset=offset)

        if path == "/dados-fiscais":
            return self.api.get_dados_fiscais(headers=headers)

        return ApiResponse(404, {"detail": "not found"})

    def post(
        self,
        url: str,
        json: dict[str, str] | None = None,
        headers: dict[str, str] | None = None,
    ) -> ApiResponse:
        _ = headers
        parsed = urlparse(url)
        if parsed.path == "/busca":
            return self.api.post_busca(payload=json)

        return ApiResponse(404, {"detail": "not found"})