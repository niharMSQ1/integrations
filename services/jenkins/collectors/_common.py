"""Shared helpers used by every Jenkins collector module."""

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
    """Standard shape of every value persisted into org_integration_data.data_source.

    Keeping this consistent across collectors means downstream consumers
    (UI, exports, audit) only learn one schema.
    """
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
