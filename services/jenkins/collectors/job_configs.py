"""Collector: job and pipeline configuration metadata."""

from __future__ import annotations

from typing import Any

from ..client import JenkinsClient
from ._common import envelope


def collect(client: JenkinsClient, template: dict[str, Any]) -> dict[str, Any]:
    endpoint = template.get("api_endpoint") or "/api/json"
    result = client.try_get_json(
        endpoint,
        params={"tree": "jobs[name,url,_class,color,buildable]"},
    )
    if result["status"] != "ok":
        return envelope(template, status=result["status"], reason=result.get("reason"))

    data = result["data"]
    jobs = data.get("jobs") or []
    inventory = [
        {
            "name": j.get("name"),
            "url": j.get("url"),
            "class": j.get("_class"),
            "color": j.get("color"),
            "buildable": j.get("buildable"),
        }
        for j in jobs
        if isinstance(j, dict)
    ]
    return envelope(
        template,
        status="ok",
        summary={
            "job_count": len(inventory),
            "buildable_count": sum(1 for j in inventory if j.get("buildable")),
        },
        raw={"jobs": inventory},
    )
