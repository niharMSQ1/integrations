"""Collector: ThinBackup plugin backup records (optional plugin)."""

from __future__ import annotations

from typing import Any

from ..client import JenkinsClient
from ._common import envelope


def collect(client: JenkinsClient, template: dict[str, Any]) -> dict[str, Any]:
    endpoint = template.get("api_endpoint") or "/thinBackup/api/json"
    result = client.try_get_json(endpoint)

    if result["status"] == "not_available":
        return envelope(
            template,
            status="plugin_missing",
            reason="ThinBackup plugin endpoint returned 404. Install/configure ThinBackup to surface backup evidence.",
        )
    if result["status"] != "ok":
        return envelope(template, status=result["status"], reason=result.get("reason"))

    data = result["data"]
    return envelope(
        template,
        status="ok",
        summary={
            "last_backup": data.get("lastBackup"),
            "next_backup": data.get("nextBackup"),
        },
        raw=data,
    )
