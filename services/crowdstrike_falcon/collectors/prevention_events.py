"""Collector: CrowdStrike prevention / block events (alerts filtered by action_taken)."""

from __future__ import annotations

import datetime
from typing import Any

from ..client import CrowdStrikeFalconClient
from ._common import cap_list, envelope


def collect(client: CrowdStrikeFalconClient, template: dict[str, Any]) -> dict[str, Any]:
    endpoint = template.get("api_endpoint") or "/alerts/queries/alerts/v2"
    since = (datetime.datetime.utcnow() - datetime.timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%SZ")
    params = {
        "limit": 100,
        "sort": "created_timestamp.desc",
        "filter": f"created_timestamp:>='{since}'+pattern_disposition_description:*'Prevented'",
    }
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
            "prevention_alert_count": len(resources),
            "total_available": pagination.get("total"),
            "window_days": 7,
            "sample_alert_ids": cap_list(resources, limit=25),
        },
        raw={"meta": meta},
    )
