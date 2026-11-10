"""Thin client for the API endpoints the console uses.

The console never imports engine code: every chart goes through the API
(POST /v1/charts/preview, POST /v1/matching/preview, GET /v1/places/search),
so using the console also exercises the API path.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx


@dataclass
class ApiError(Exception):
    """A problem+json error (or transport failure) from the API."""

    status: int
    code: str
    title: str
    detail: str | None = None

    def __str__(self) -> str:
        return f"{self.status} {self.code}: {self.title}" + (
            f" ({self.detail})" if self.detail else ""
        )


class ApiClient:
    """Calls the API with the console token and the chosen language."""

    def __init__(
        self,
        base_url: str = "",
        token: str | None = None,
        lang: str = "en",
        http: httpx.Client | None = None,
        timeout: float = 60.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.lang = lang
        # fastapi.testclient.TestClient is an httpx.Client too (used by the tests).
        self.http = http if http is not None else httpx.Client(timeout=timeout)

    def _headers(self) -> dict[str, str]:
        h = {"Accept-Language": self.lang}
        if self.token:
            h["X-Console-Token"] = self.token
        return h

    def _check(self, r: httpx.Response) -> dict[str, Any]:
        if r.status_code >= 400:
            try:
                p = r.json()
            except ValueError:
                p = {}
            raise ApiError(
                r.status_code,
                p.get("code", "error"),
                p.get("title", r.reason_phrase),
                p.get("detail"),
            )
        body: dict[str, Any] = r.json()
        return body

    def _send(self, method: str, path: str, **kwargs: Any) -> dict[str, Any]:
        """One request; transport failures become ApiError(status=0) for the UI."""
        try:
            r = self.http.request(
                method, f"{self.base_url}{path}", headers=self._headers(), **kwargs
            )
        except httpx.HTTPError as exc:
            raise ApiError(
                0, "api_unreachable", "Could not reach the API", type(exc).__name__
            ) from exc
        return self._check(r)

    def search_places(
        self, q: str, lang: str | None = None, limit: int = 10
    ) -> list[dict[str, Any]]:
        params = {"q": q, "lang": lang or self.lang, "limit": limit}
        return list(self._send("GET", "/v1/places/search", params=params)["data"]["items"])

    def chart_preview(self, body: dict[str, Any]) -> dict[str, Any]:
        """Full response {data, meta}."""
        return self._send("POST", "/v1/charts/preview", json=body)

    def matching_preview(self, body: dict[str, Any]) -> dict[str, Any]:
        return self._send("POST", "/v1/matching/preview", json=body)

    def chart_image(self, body: dict[str, Any]) -> bytes:
        """Production chart image (SVG or PNG bytes) from POST /v1/charts/preview/image."""
        try:
            r = self.http.request(
                "POST",
                f"{self.base_url}/v1/charts/preview/image",
                headers=self._headers(),
                json=body,
            )
        except httpx.HTTPError as exc:
            raise ApiError(
                0, "api_unreachable", "Could not reach the API", type(exc).__name__
            ) from exc
        if r.status_code >= 400:
            self._check(r)
        return r.content

    def horoscope_generic(self, sign_key: str, period: str, on: str) -> dict[str, Any]:
        """Freshly computed generic horoscope {data, meta}."""
        params = {"period": period, "date": on}
        return self._send("GET", f"/v1/horoscope/{sign_key}/preview", params=params)

    def horoscope_personal(self, body: dict[str, Any]) -> dict[str, Any]:
        """Personal horoscope for unsaved birth details {data, meta}."""
        return self._send("POST", "/v1/horoscope/preview", json=body)

    def version(self) -> dict[str, Any]:
        return dict(self._send("GET", "/v1/version")["data"])
