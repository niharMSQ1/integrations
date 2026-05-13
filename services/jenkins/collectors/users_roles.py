"""Collector: Jenkins users and role assignments."""

from __future__ import annotations

from typing import Any

from ..client import JenkinsClient
from ._common import envelope


def collect(client: JenkinsClient, template: dict[str, Any]) -> dict[str, Any]:
    endpoint = template.get("api_endpoint") or "/asynchPeople/api/json"
    result = client.try_get_json(endpoint, params={"depth": 1})
    if result["status"] != "ok":
        return envelope(template, status=result["status"], reason=result.get("reason"))

    data = result["data"]
    users = data.get("users") or []
    user_ids = [
        u.get("user", {}).get("fullName") or u.get("user", {}).get("absoluteUrl")
        for u in users
        if isinstance(u, dict)
    ]
    return envelope(
        template,
        status="ok",
        summary={
            "user_count": len(users) if isinstance(users, list) else None,
            "user_ids": [uid for uid in user_ids if uid],
        },
        raw={"users": users},
    )
