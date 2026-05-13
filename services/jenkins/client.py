"""Thin synchronous HTTP client around the Jenkins REST API.

We use Basic Auth (username + api_token) which Jenkins recommends for
script/programmatic access. The client also resolves Jenkins' CSRF crumb
lazily so future POST requests work out of the box.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from core.config import get_settings


@dataclass
class JenkinsClient:
    base_url: str
    username: str
    api_token: str
    verify_ssl: bool = True

    def __post_init__(self) -> None:
        self.base_url = self.base_url.rstrip("/")
        timeout = get_settings().HTTP_TIMEOUT_SECONDS
        self._client = httpx.Client(
            base_url=self.base_url,
            auth=(self.username, self.api_token),
            verify=self.verify_ssl,
            timeout=timeout,
            headers={"Accept": "application/json"},
        )
        self._crumb: tuple[str, str] | None = None

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> "JenkinsClient":
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()

    def _get_crumb(self) -> tuple[str, str] | None:
        if self._crumb is not None:
            return self._crumb
        try:
            resp = self._client.get("/crumbIssuer/api/json")
            if resp.status_code == 200:
                data = resp.json()
                self._crumb = (data["crumbRequestField"], data["crumb"])
            else:
                self._crumb = ("", "")
        except httpx.HTTPError:
            self._crumb = ("", "")
        return self._crumb

    def get_json(self, path: str, *, params: dict[str, Any] | None = None) -> dict[str, Any]:
        resp = self._client.get(path, params=params)
        resp.raise_for_status()
        if not resp.content:
            return {}
        ctype = resp.headers.get("content-type", "")
        if "application/json" in ctype:
            return resp.json()
        return {"raw": resp.text}

    def try_get_json(self, path: str, *, params: dict[str, Any] | None = None) -> dict[str, Any]:
        """Like ``get_json`` but never raises - returns a status envelope on failure.

        Useful for collectors that depend on optional plugins (Audit Trail,
        ThinBackup) which may not be installed on a given controller.
        """
        try:
            resp = self._client.get(path, params=params)
        except httpx.HTTPError as exc:
            return {"status": "error", "reason": str(exc)}
        if resp.status_code == 404:
            return {"status": "not_available", "http_status": 404}
        if resp.status_code >= 400:
            return {
                "status": "error",
                "http_status": resp.status_code,
                "reason": resp.text[:500],
            }
        ctype = resp.headers.get("content-type", "")
        if "application/json" in ctype:
            return {"status": "ok", "data": resp.json()}
        return {"status": "ok", "data": {"raw": resp.text[:2000]}}
