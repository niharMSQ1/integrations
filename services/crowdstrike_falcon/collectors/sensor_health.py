"""Collector: CrowdStrike sensor health / online state distribution."""

from __future__ import annotations

from typing import Any

from ..client import CrowdStrikeFalconClient
from ._common import envelope


def collect(client: CrowdStrikeFalconClient, template: dict[str, Any]) -> dict[str, Any]:
    endpoint = template.get("api_endpoint") or "/devices/queries/online-state/v1"
    params = {"limit": 100}
    result = client.try_get_json(endpoint, params=params)
    if result["status"] != "ok":
        return envelope(template, status=result["status"], reason=result.get("reason"))

    data = result["data"] or {}
    resources = data.get("resources") or []
    meta = data.get("meta") or {}
    pagination = meta.get("pagination") or {}
    return envelope(
        template,
        status="ok",
        summary={
            "sensor_state_records": len(resources),
            "total_available": pagination.get("total"),
        },
        raw={"meta": meta},
    )
