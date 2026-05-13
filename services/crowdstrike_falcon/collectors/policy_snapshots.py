"""Collector: CrowdStrike prevention policy snapshots."""

from __future__ import annotations

from typing import Any

from ..client import CrowdStrikeFalconClient
from ._common import cap_list, envelope


def collect(client: CrowdStrikeFalconClient, template: dict[str, Any]) -> dict[str, Any]:
    endpoint = template.get("api_endpoint") or "/policy/queries/prevention/v1"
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
            "policy_id_count": len(resources),
            "total_policies": pagination.get("total"),
            "sample_policy_ids": cap_list(resources, limit=25),
        },
        raw={"meta": meta},
    )
