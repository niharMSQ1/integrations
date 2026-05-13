"""Collector: Jenkins agents / nodes inventory."""

from __future__ import annotations

from typing import Any

from ..client import JenkinsClient
from ._common import envelope


def collect(client: JenkinsClient, template: dict[str, Any]) -> dict[str, Any]:
    endpoint = template.get("api_endpoint") or "/computer/api/json"
    result = client.try_get_json(endpoint, params={"depth": 1})
    if result["status"] != "ok":
        return envelope(template, status=result["status"], reason=result.get("reason"))

    data = result["data"]
    computers = data.get("computer") or []
    inventory = [
        {
            "display_name": c.get("displayName"),
            "offline": c.get("offline"),
            "temporarily_offline": c.get("temporarilyOffline"),
            "num_executors": c.get("numExecutors"),
            "launch_supported": c.get("launchSupported"),
        }
        for c in computers
        if isinstance(c, dict)
    ]
    return envelope(
        template,
        status="ok",
        summary={
            "node_count": len(inventory),
            "offline_count": sum(1 for n in inventory if n.get("offline")),
            "busy_executors": data.get("busyExecutors"),
            "total_executors": data.get("totalExecutors"),
        },
        raw={"nodes": inventory},
    )
