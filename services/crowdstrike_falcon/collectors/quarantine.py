"""Collector: CrowdStrike quarantined files."""

from __future__ import annotations

from typing import Any

from ..client import CrowdStrikeFalconClient
from ._common import cap_list, envelope


def collect(client: CrowdStrikeFalconClient, template: dict[str, Any]) -> dict[str, Any]:
    endpoint = template.get("api_endpoint") or "/quarantine/queries/quarantined-files/v1"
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
            "quarantined_file_count": len(resources),
            "total_quarantined": pagination.get("total"),
            "sample_file_ids": cap_list(resources, limit=25),
        },
        raw={"meta": meta},
    )
