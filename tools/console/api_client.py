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
    """Calls the API with the tester's access token (staging/prod) or the
    console token (local dev) and the chosen language."""

    def __init__(
        self,
        base_url: str = "",
        token: str | None = None,
        lang: str = "en",
        http: httpx.Client | None = None,
        timeout: float = 60.0,
        bearer: str | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.bearer = bearer
        self.lang = lang
        # fastapi.testclient.TestClient is an httpx.Client too (used by the tests).
        self.http = http if http is not None else httpx.Client(timeout=timeout)

    def _headers(self) -> dict[str, str]:
        h = {"Accept-Language": self.lang}
        if self.bearer:
            h["Authorization"] = f"Bearer {self.bearer}"
        elif self.token:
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

    def me(self) -> dict[str, Any]:
        """The signed-in account (role stored on the account)."""
        return dict(self._send("GET", "/v1/me")["data"])

    # Tenant administration (admin role): /v1/admin/tenants.

    def tenants(self) -> list[dict[str, Any]]:
        return list(self._send("GET", "/v1/admin/tenants")["data"]["items"])

    def register_tenant(self, body: dict[str, Any]) -> dict[str, Any]:
        """{tenant, client_id, client_secret}: the secret is shown only in this response."""
        return dict(self._send("POST", "/v1/admin/tenants", json=body)["data"])

    def rotate_tenant(self, slug: str) -> dict[str, Any]:
        return dict(self._send("POST", f"/v1/admin/tenants/{slug}/rotate")["data"])

    def update_tenant(self, slug: str, changes: dict[str, Any]) -> dict[str, Any]:
        return dict(self._send("PATCH", f"/v1/admin/tenants/{slug}", json=changes)["data"])

    def tenant_usage_overview(self, days: int) -> dict[str, Any]:
        return dict(self._send("GET", "/v1/admin/tenants/usage", params={"days": days})["data"])

    def tenant_usage(self, slug: str, days: int) -> dict[str, Any]:
        path = f"/v1/admin/tenants/{slug}/usage"
        return dict(self._send("GET", path, params={"days": days})["data"])

    def chart_preview(self, body: dict[str, Any]) -> dict[str, Any]:
        """Full response {data, meta}."""
        return self._send("POST", "/v1/charts/preview", json=body)

    def report_preview(self, body: dict[str, Any]) -> dict[str, Any]:
        """Birth-chart report: doshas, yogas, Sade Sati, key events."""
        return dict(self._send("POST", "/v1/charts/preview/report", json=body)["data"])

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

    # -- Stage 7: console subjects, events, check-ins, consent, learning ----------

    def subjects(self) -> list[dict[str, Any]]:
        return list(self._send("GET", "/v1/console/subjects")["data"]["items"])

    def create_subject(self, test_profile_id: str, body: dict[str, Any]) -> dict[str, Any]:
        return dict(
            self._send("POST", f"/v1/console/subjects/{test_profile_id}", json=body)["data"]
        )

    def events(self, profile_id: str) -> list[dict[str, Any]]:
        path = f"/v1/console/profiles/{profile_id}/events"
        return list(self._send("GET", path)["data"]["items"])

    def add_event(self, profile_id: str, body: dict[str, Any]) -> dict[str, Any]:
        path = f"/v1/console/profiles/{profile_id}/events"
        return dict(self._send("POST", path, json=body)["data"])

    def add_events(self, profile_id: str, events: list[dict[str, Any]]) -> list[dict[str, Any]]:
        path = f"/v1/console/profiles/{profile_id}/events/batch"
        return list(self._send("POST", path, json={"events": events})["data"]["items"])

    def verify_event(self, profile_id: str, event_id: str, verified: bool) -> dict[str, Any]:
        path = f"/v1/console/profiles/{profile_id}/events/{event_id}"
        return dict(self._send("PATCH", path, json={"verified": verified})["data"])

    def delete_event(self, profile_id: str, event_id: str) -> None:
        try:
            r = self.http.request(
                "DELETE",
                f"{self.base_url}/v1/console/profiles/{profile_id}/events/{event_id}",
                headers=self._headers(),
            )
        except httpx.HTTPError as exc:
            raise ApiError(
                0, "api_unreachable", "Could not reach the API", type(exc).__name__
            ) from exc
        if r.status_code >= 400:
            self._check(r)

    def set_consent(self, profile_id: str, granted: bool, version: str) -> dict[str, Any]:
        body = {"training_consent": granted, "consent_text_version": version}
        path = f"/v1/console/profiles/{profile_id}/consent"
        return dict(self._send("PUT", path, json=body)["data"])

    def store_horoscope(self, profile_id: str, period: str, on: str) -> dict[str, Any]:
        path = f"/v1/console/profiles/{profile_id}/horoscope"
        return dict(self._send("POST", path, json={"period": period, "date": on})["data"])

    def predictions(self, profile_id: str) -> list[dict[str, Any]]:
        path = f"/v1/console/profiles/{profile_id}/predictions"
        return list(self._send("GET", path)["data"]["items"])

    def pending(self, profile_id: str) -> list[dict[str, Any]]:
        path = f"/v1/console/profiles/{profile_id}/feedback/pending"
        return list(self._send("GET", path)["data"]["items"])

    def feedback(self, prediction_id: str, outcome: str) -> dict[str, Any]:
        path = f"/v1/console/predictions/{prediction_id}/feedback"
        return dict(self._send("POST", path, json={"outcome": outcome})["data"])

    def react(self, profile_id: str, body: dict[str, Any]) -> dict[str, Any]:
        path = f"/v1/console/profiles/{profile_id}/reactions"
        return dict(self._send("POST", path, json=body)["data"])

    def learning(self) -> dict[str, Any]:
        return dict(self._send("GET", "/v1/console/learning")["data"])

    # -- Stage 7A: questions and backtests -----------------------------------------

    def question_preview(self, body: dict[str, Any]) -> dict[str, Any]:
        return self._send("POST", "/v1/questions/preview", json=body)

    def validate_past(self, profile_id: str, body: dict[str, Any]) -> dict[str, Any]:
        """Blind check on a past event (Step 1 of the accuracy programme)."""
        path = f"/v1/console/profiles/{profile_id}/validations"
        return dict(self._send("POST", path, json=body)["data"])

    def validations(self, profile_id: str) -> dict[str, Any]:
        path = f"/v1/console/profiles/{profile_id}/validations"
        return dict(self._send("GET", path)["data"])

    def ask_subject(self, profile_id: str, body: dict[str, Any]) -> dict[str, Any]:
        return self._send("POST", f"/v1/console/profiles/{profile_id}/questions", json=body)

    def subject_questions(self, profile_id: str) -> list[dict[str, Any]]:
        path = f"/v1/console/profiles/{profile_id}/questions"
        return list(self._send("GET", path)["data"]["items"])

    def run_backtest(self, body: dict[str, Any]) -> dict[str, Any]:
        return dict(self._send("POST", "/v1/console/backtests", json=body, timeout=600)["data"])

    def backtests(self) -> list[dict[str, Any]]:
        return list(self._send("GET", "/v1/console/backtests")["data"]["items"])

    def backtest(self, run_id: str) -> dict[str, Any]:
        return dict(self._send("GET", f"/v1/console/backtests/{run_id}")["data"])

    # ---- data collection (accuracy programme, Step 2)

    def _delete(self, path: str, params: dict[str, Any]) -> None:
        try:
            r = self.http.request(
                "DELETE", f"{self.base_url}{path}", headers=self._headers(), params=params
            )
        except httpx.HTTPError as exc:
            raise ApiError(
                0, "api_unreachable", "Could not reach the API", type(exc).__name__
            ) from exc
        if r.status_code >= 400:
            self._check(r)

    def add_person(self, body: dict[str, Any]) -> dict[str, Any]:
        return dict(self._send("POST", "/v1/console/people", json=body)["data"])

    def import_sheet(self, body: dict[str, Any]) -> dict[str, Any]:
        return dict(self._send("POST", "/v1/console/imports", json=body)["data"])

    def create_invite(self, body: dict[str, Any]) -> dict[str, Any]:
        return dict(self._send("POST", "/v1/console/invites", json=body)["data"])

    def invites(self, tester: str) -> list[dict[str, Any]]:
        r = self._send("GET", "/v1/console/invites", params={"tester": tester})
        return list(r["data"]["items"])

    def revoke_invite(self, invite_id: str, tester: str) -> None:
        self._delete(f"/v1/console/invites/{invite_id}", {"tester": tester})

    def submissions(self, tester: str) -> list[dict[str, Any]]:
        r = self._send("GET", "/v1/console/submissions", params={"tester": tester})
        return list(r["data"]["items"])

    def approve_submission(self, test_profile_id: str, tester: str) -> dict[str, Any]:
        path = f"/v1/console/submissions/{test_profile_id}/approve"
        return dict(self._send("POST", path, json={"tester": tester})["data"])

    def reject_submission(self, test_profile_id: str, tester: str) -> None:
        self._delete(f"/v1/console/submissions/{test_profile_id}", {"tester": tester})

    def collection(self) -> dict[str, Any]:
        return dict(self._send("GET", "/v1/console/collection")["data"])
