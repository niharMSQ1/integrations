"""Collector: Endpoint telemetry coverage indicator.

Raw endpoint telemetry is normally not pulled via REST - it is streamed via
Falcon Data Replicator (FDR) into your SIEM. For evidence purposes we instead
record an inventory-based coverage snapshot (sensor counts + Falcon Streaming
API session count) so auditors can see telemetry collection is *enabled*.
"""

from __future__ import annotations

from typing import Any

from ..client import CrowdStrikeFalconClient
from ._common import envelope


def collect(client: CrowdStrikeFalconClient, template: dict[str, Any]) -> dict[str, Any]:
    # The endpoint stored in evidence_master_templates.api_endpoint is just for
    # documentation - we hit two different endpoints below.
    devices = client.try_get_json("/devices/queries/devices/v1", params={"limit": 1})
    streams = client.try_get_json("/sensors/entities/datafeed/v2")

    coverage_total: int | None = None
    if devices.get("status") == "ok":
        coverage_total = ((devices.get("data") or {}).get("meta") or {}).get("pagination", {}).get("total")

    streaming_sessions: int | None = None
    streaming_status = streams.get("status")
    if streaming_status == "ok":
        streaming_sessions = len(((streams.get("data") or {}).get("resources") or []))

    return envelope(
        template,
        status="ok",
        summary={
            "managed_endpoint_total": coverage_total,
            "streaming_api_status": streaming_status,
            "streaming_session_count": streaming_sessions,
            "note": "Endpoint event telemetry is delivered via Falcon Data Replicator / Streaming API, not via REST.",
        },
    )
