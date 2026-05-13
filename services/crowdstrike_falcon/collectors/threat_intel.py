"""Collector: CrowdStrike Falcon Intelligence indicators of compromise (IOCs).

Falcon Intelligence is a separately-licensed module; API clients without
``Intel:read`` scope receive 403 here which we surface as
``status="forbidden"`` rather than failing the whole sync.
"""

from __future__ import annotations

from typing import Any

from ..client import CrowdStrikeFalconClient
from ._common import cap_list, envelope


def collect(client: CrowdStrikeFalconClient, template: dict[str, Any]) -> dict[str, Any]:
    endpoint = template.get("api_endpoint") or "/intel/queries/indicators/v1"
    params = {"limit": 100, "sort": "_marker.desc"}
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
            "ioc_count": len(resources),
            "total_iocs": pagination.get("total"),
            "sample_iocs": cap_list(resources, limit=25),
        },
        raw={"meta": meta},
    )
