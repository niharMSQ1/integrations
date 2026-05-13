"""Collector: Jenkins global configuration snapshot."""

from __future__ import annotations

from typing import Any

from ..client import JenkinsClient
from ._common import envelope


def collect(client: JenkinsClient, template: dict[str, Any]) -> dict[str, Any]:
    endpoint = template.get("api_endpoint") or "/api/json"
    result = client.try_get_json(endpoint)
    if result["status"] != "ok":
        return envelope(template, status=result["status"], reason=result.get("reason"))

    data = result["data"]
    return envelope(
        template,
        status="ok",
        summary={
            "mode": data.get("mode"),
            "node_name": data.get("nodeName"),
            "quieting_down": data.get("quietingDown"),
            "use_security": data.get("useSecurity"),
            "version": data.get("version"),
        },
        raw=data,
    )
