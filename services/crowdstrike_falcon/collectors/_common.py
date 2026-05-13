"""Shared helpers used by every CrowdStrike Falcon collector module."""

from __future__ import annotations

import datetime
from typing import Any


def now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def envelope(
    template: dict[str, Any],
    *,
    status: str,
    summary: dict[str, Any] | None = None,
    raw: Any = None,
    reason: str | None = None,
) -> dict[str, Any]:
    """Standard shape persisted into org_integration_data.data_source."""
    payload: dict[str, Any] = {
        "template_code": template.get("code"),
        "template_name": template.get("name"),
        "api_endpoint": template.get("api_endpoint"),
        "fetched_at": now_iso(),
        "status": status,
    }
    if summary is not None:
        payload["summary"] = summary
    if raw is not None:
        payload["raw"] = raw
    if reason is not None:
        payload["reason"] = reason
    return payload


def cap_list(items: list[Any] | None, *, limit: int = 25) -> list[Any]:
    """Trim a list to a sensible size before persisting to keep payloads small."""
    if not items:
        return []
    return items[:limit]
