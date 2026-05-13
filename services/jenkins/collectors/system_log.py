"""Collector: Jenkins controller system log metadata."""

from __future__ import annotations

from typing import Any

from ..client import JenkinsClient
from ._common import envelope


def collect(client: JenkinsClient, template: dict[str, Any]) -> dict[str, Any]:
    endpoint = template.get("api_endpoint") or "/manage/log/api/json"
    result = client.try_get_json(endpoint)
    if result["status"] != "ok":
        return envelope(template, status=result["status"], reason=result.get("reason"))

    data = result["data"]
    recorders = data.get("logRecorders") or data.get("recorders") or []
    return envelope(
        template,
        status="ok",
        summary={
            "log_recorder_count": len(recorders) if isinstance(recorders, list) else None,
            "log_recorders": [r.get("name") for r in recorders] if isinstance(recorders, list) else [],
        },
        raw=data,
    )
