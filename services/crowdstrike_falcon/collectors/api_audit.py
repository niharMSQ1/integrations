"""Collector: API-client activity audit (last 30 days, filtered by api action types)."""

from __future__ import annotations

import datetime
from typing import Any

from ..client import CrowdStrikeFalconClient
from ._common import cap_list, envelope


def collect(client: CrowdStrikeFalconClient, template: dict[str, Any]) -> dict[str, Any]:
    endpoint = template.get("api_endpoint") or "/audits/queries/audit-events/v1"
    since = (datetime.datetime.utcnow() - datetime.timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
    params = {
        "limit": 100,
        "sort": "time.desc",
        "filter": f"time:>='{since}'+service_name:'apiClients'",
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
            "api_audit_event_count": len(resources),
            "total_available": pagination.get("total"),
            "window_days": 30,
            "sample_event_ids": cap_list(resources, limit=25),
        },
        raw={"meta": meta},
    )
