"""Collector: Audit Trail plugin events (optional plugin)."""

from __future__ import annotations

from typing import Any

from ..client import JenkinsClient
from ._common import envelope


def collect(client: JenkinsClient, template: dict[str, Any]) -> dict[str, Any]:
    endpoint = template.get("api_endpoint") or "/audit-trail/api/json"
    result = client.try_get_json(endpoint)

    if result["status"] == "not_available":
        return envelope(
            template,
            status="plugin_missing",
            reason="Audit Trail plugin endpoint returned 404. Install the plugin to capture admin actions.",
        )
    if result["status"] != "ok":
        return envelope(template, status=result["status"], reason=result.get("reason"))

    data = result["data"]
    loggers = data.get("loggers") or []
    return envelope(
        template,
        status="ok",
        summary={
            "logger_count": len(loggers) if isinstance(loggers, list) else None,
        },
        raw=data,
    )
