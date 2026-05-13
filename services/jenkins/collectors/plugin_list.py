"""Collector: installed Jenkins plugins with versions."""

from __future__ import annotations

from typing import Any

from ..client import JenkinsClient
from ._common import envelope


def collect(client: JenkinsClient, template: dict[str, Any]) -> dict[str, Any]:
    endpoint = template.get("api_endpoint") or "/pluginManager/api/json"
    result = client.try_get_json(endpoint, params={"depth": 1})
    if result["status"] != "ok":
        return envelope(template, status=result["status"], reason=result.get("reason"))

    data = result["data"]
    plugins = data.get("plugins") or []
    inventory = [
        {
            "short_name": p.get("shortName"),
            "version": p.get("version"),
            "enabled": p.get("enabled"),
            "active": p.get("active"),
            "has_update": p.get("hasUpdate"),
        }
        for p in plugins
        if isinstance(p, dict)
    ]
    return envelope(
        template,
        status="ok",
        summary={
            "plugin_count": len(inventory),
            "plugins_with_updates": sum(1 for p in inventory if p.get("has_update")),
        },
        raw={"plugins": inventory},
    )
