"""Pre-flight Jenkins connection test used by /configure."""

from __future__ import annotations

from typing import Any

import httpx

from core.errors import AppError

from .client import JenkinsClient


def test_connection(config: dict[str, Any]) -> dict[str, Any]:
    """Verify the supplied Jenkins credentials by calling ``GET /api/json``.

    Raises ``AppError(400, "jenkins_connection_failed", ...)`` on any failure
    so the caller can return a clean 400 to the API consumer. On success,
    returns a small dict describing the controller (mode, nodeName, version).
    """
    base_url = (config.get("base_url") or "").strip()
    username = (config.get("username") or "").strip()
    api_token = (config.get("api_token") or "").strip()
    verify_ssl = bool(config.get("verify_ssl", True))

    if not base_url or not username or not api_token:
        raise AppError(
            status_code=422,
            code="configuration_keys_missing",
            message="Required Jenkins configuration keys are missing.",
            details={
                "missing": [
                    k for k, v in {
                        "base_url": base_url,
                        "username": username,
                        "api_token": api_token,
                    }.items() if not v
                ]
            },
        )

    try:
        with JenkinsClient(
            base_url=base_url,
            username=username,
            api_token=api_token,
            verify_ssl=verify_ssl,
        ) as client:
            data = client.get_json(
                "/api/json",
                params={"tree": "mode,nodeName,quietingDown,useSecurity"},
            )
    except httpx.HTTPStatusError as exc:
        raise AppError(
            status_code=400,
            code="jenkins_connection_failed",
            message=f"Jenkins returned HTTP {exc.response.status_code} for /api/json.",
            details={"http_status": exc.response.status_code},
        ) from exc
    except httpx.HTTPError as exc:
        raise AppError(
            status_code=400,
            code="jenkins_connection_failed",
            message=f"Could not reach Jenkins at {base_url}.",
            details={"reason": str(exc)},
        ) from exc

    return {
        "mode": data.get("mode"),
        "node_name": data.get("nodeName"),
        "quieting_down": data.get("quietingDown"),
        "use_security": data.get("useSecurity"),
    }
