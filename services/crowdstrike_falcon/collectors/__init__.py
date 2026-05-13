"""Registry of CrowdStrike Falcon evidence collectors keyed by template code.

Adding a new evidence template means:
    1. Insert a row into evidence_master_templates with a unique `code`.
    2. Create a collector function and register it below.

The orchestrator looks up `REGISTRY[template.code]` at runtime; templates
without a matching collector are skipped with a logged warning.
"""

from __future__ import annotations

from typing import Any, Callable

from ..client import CrowdStrikeFalconClient

from . import (
    alerts,
    api_audit,
    audit_logs,
    device_inventory,
    policy_snapshots,
    prevention_events,
    quarantine,
    sensor_health,
    telemetry,
    threat_intel,
)

CollectorFn = Callable[[CrowdStrikeFalconClient, dict[str, Any]], dict[str, Any]]

REGISTRY: dict[str, CollectorFn] = {
    "CS_ALERTS": alerts.collect,
    "CS_DEVICE_INVENTORY": device_inventory.collect,
    "CS_AUDIT_LOGS": audit_logs.collect,
    "CS_PREVENTION_EVENTS": prevention_events.collect,
    "CS_SENSOR_HEALTH": sensor_health.collect,
    "CS_POLICY_SNAPSHOTS": policy_snapshots.collect,
    "CS_QUARANTINE": quarantine.collect,
    "CS_THREAT_INTEL": threat_intel.collect,
    "CS_API_AUDIT": api_audit.collect,
    "CS_TELEMETRY": telemetry.collect,
}


def get_collector(code: str) -> CollectorFn | None:
    return REGISTRY.get(code)
