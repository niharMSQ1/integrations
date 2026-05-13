"""Thin synchronous HTTP client for the CrowdStrike Falcon API.

Auth is OAuth2 client-credentials: we POST client_id + client_secret to
``/oauth2/token``, receive a short-lived bearer token (default ~30 min), and
attach it as ``Authorization: Bearer <token>`` to every subsequent call.
The token is cached on the client instance and refreshed automatically when
it expires or when the server returns 401.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

import httpx

from core.config import get_settings


@dataclass
class CrowdStrikeFalconClient:
    base_url: str
    client_id: str
    client_secret: str
    verify_ssl: bool = True

    _token: str | None = field(default=None, init=False, repr=False)
    _token_expiry_epoch: float = field(default=0.0, init=False, repr=False)

    def __post_init__(self) -> None:
        self.base_url = self.base_url.rstrip("/")
        timeout = get_settings().HTTP_TIMEOUT_SECONDS
        # follow_redirects=True is required because CrowdStrike returns a 308
        # Permanent Redirect when you hit the wrong regional cloud
        # (e.g. api.crowdstrike.com -> api.us-2.crowdstrike.com). 308 preserves
        # method + body, so httpx safely re-POSTs the form-encoded token request.
        self._http = httpx.Client(
            base_url=self.base_url,
            verify=self.verify_ssl,
            timeout=timeout,
            follow_redirects=True,
            headers={"Accept": "application/json"},
        )

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> "CrowdStrikeFalconClient":
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()

    # ------------------------------------------------------------------
    # Token handling
    # ------------------------------------------------------------------
    def _is_token_valid(self) -> bool:
        # Refresh ~30s before expiry to avoid race conditions mid-request.
        return bool(self._token) and (time.time() + 30) < self._token_expiry_epoch

    def fetch_token(self) -> str:
        """Obtain a fresh OAuth2 bearer token. Raises httpx.HTTPStatusError on failure."""
        resp = self._http.post(
            "/oauth2/token",
            data={
                "client_id": self.client_id,
                "client_secret": self.client_secret,
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        # If the request was redirected (regional cloud), pin the client to the
        # resolved host so every subsequent call goes there directly. Saves a
        # round trip per request.
        resolved_host = f"{resp.url.scheme}://{resp.url.host}"
        if resolved_host.rstrip("/") != self.base_url.rstrip("/"):
            self.base_url = resolved_host
            self._http.base_url = httpx.URL(resolved_host)
        resp.raise_for_status()
        payload = resp.json()
        self._token = payload["access_token"]
        expires_in = int(payload.get("expires_in", 1800))
        self._token_expiry_epoch = time.time() + expires_in
        return self._token

    def _ensure_token(self) -> str:
        if not self._is_token_valid():
            self.fetch_token()
        assert self._token is not None
        return self._token

    def _auth_header(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._ensure_token()}"}

    # ------------------------------------------------------------------
    # Request helpers
    # ------------------------------------------------------------------
    def get_json(self, path: str, *, params: dict[str, Any] | None = None) -> dict[str, Any]:
        resp = self._http.get(path, params=params, headers=self._auth_header())
        if resp.status_code == 401:
            # Token may have expired early; refresh once and retry.
            self.fetch_token()
            resp = self._http.get(path, params=params, headers=self._auth_header())
        resp.raise_for_status()
        if not resp.content:
            return {}
        ctype = resp.headers.get("content-type", "")
        if "application/json" in ctype:
            return resp.json()
        return {"raw": resp.text}

    def try_get_json(self, path: str, *, params: dict[str, Any] | None = None) -> dict[str, Any]:
        """Like ``get_json`` but never raises - returns a status envelope on failure.

        Useful for collectors that depend on optional scopes (e.g. Falcon
        Intelligence) which the supplied API client may not have access to.
        """
        try:
            resp = self._http.get(path, params=params, headers=self._auth_header())
            if resp.status_code == 401:
                self.fetch_token()
                resp = self._http.get(path, params=params, headers=self._auth_header())
        except httpx.HTTPError as exc:
            return {"status": "error", "reason": str(exc)}
        if resp.status_code == 403:
            return {
                "status": "forbidden",
                "http_status": 403,
                "reason": "API client missing the required scope for this endpoint.",
            }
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
