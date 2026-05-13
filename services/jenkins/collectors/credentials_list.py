"""Collector: Jenkins credentials inventory (IDs and scope only, never values)."""

from __future__ import annotations

from typing import Any

from ..client import JenkinsClient
from ._common import envelope


def collect(client: JenkinsClient, template: dict[str, Any]) -> dict[str, Any]:
    endpoint = (
        template.get("api_endpoint")
        or "/credentials/store/system/domain/_/api/json"
    )
    result = client.try_get_json(
        endpoint,
        params={"tree": "credentials[id,description,scope,typeName,fullName]"},
    )
    if result["status"] != "ok":
        return envelope(template, status=result["status"], reason=result.get("reason"))

    data = result["data"]
    creds = data.get("credentials") or []
    inventory = [
        {
            "id": c.get("id"),
            "description": c.get("description"),
            "scope": c.get("scope"),
            "type_name": c.get("typeName"),
            "full_name": c.get("fullName"),
        }
        for c in creds
        if isinstance(c, dict)
    ]
    return envelope(
        template,
        status="ok",
        summary={"credential_count": len(inventory)},
        raw={"credentials": inventory},
    )
