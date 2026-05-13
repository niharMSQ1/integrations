"""Pre-flight CrowdStrike Falcon connection test used by /configure."""

from __future__ import annotations

from typing import Any

import httpx

from core.errors import AppError

from .client import CrowdStrikeFalconClient


def test_connection(config: dict[str, Any]) -> dict[str, Any]:
    """Verify CrowdStrike credentials.

    Strategy:
        1. POST /oauth2/token with the client_id + client_secret. A 200 here
           proves the credentials work.
        2. GET /devices/queries/devices/v1?limit=1 with the token. This proves
           the API client has at least *some* read scope (Hosts:read). If your
           client deliberately lacks Hosts:read the call returns 403 which we
           surface as a 400 to the caller so they can re-issue with proper scopes.
    """
    base_url = (config.get("base_url") or "https://api.crowdstrike.com").strip()
    client_id = (config.get("client_id") or "").strip()
    client_secret = (config.get("client_secret") or "").strip()
    verify_ssl = bool(config.get("verify_ssl", True))

    if not base_url or not client_id or not client_secret:
        raise AppError(
            status_code=422,
            code="configuration_keys_missing",
            message="Required CrowdStrike Falcon configuration keys are missing.",
            details={
                "missing": [
                    k for k, v in {
                        "base_url": base_url,
                        "client_id": client_id,
                        "client_secret": client_secret,
                    }.items() if not v
                ]
            },
        )

    try:
        with CrowdStrikeFalconClient(
            base_url=base_url,
            client_id=client_id,
            client_secret=client_secret,
            verify_ssl=verify_ssl,
        ) as client:
            client.fetch_token()
            ping = client.try_get_json("/devices/queries/devices/v1", params={"limit": 1})
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        if status == 401 or status == 403:
            raise AppError(
                status_code=400,
                code="crowdstrike_falcon_auth_failed",
                message="CrowdStrike rejected the client credentials.",
                details={"http_status": status, "body": exc.response.text[:500]},
            ) from exc
        raise AppError(
            status_code=400,
            code="crowdstrike_falcon_connection_failed",
            message=f"CrowdStrike returned HTTP {status} during token exchange.",
            details={"http_status": status},
        ) from exc
    except httpx.HTTPError as exc:
        raise AppError(
            status_code=400,
            code="crowdstrike_falcon_connection_failed",
            message=f"Could not reach CrowdStrike at {base_url}.",
            details={"reason": str(exc)},
        ) from exc

    if ping["status"] == "forbidden":
        raise AppError(
            status_code=400,
            code="crowdstrike_falcon_scope_missing",
            message="The API client authenticated but lacks Hosts:read scope.",
            details=ping,
        )

    return {
        "base_url": base_url,
        "ping_status": ping["status"],
    }
