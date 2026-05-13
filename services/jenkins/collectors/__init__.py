"""Registry of Jenkins evidence collectors keyed by evidence_master_templates.code.

Adding a new evidence template means:
    1. Insert a row into evidence_master_templates with a unique `code`.
    2. Create a collector function and register it below.

The orchestrator looks up `REGISTRY[template.code]` at runtime - templates
without a matching collector are skipped with a logged warning.
"""

from __future__ import annotations

from typing import Any, Callable

from ..client import JenkinsClient

from . import (
    audit_trail,
    backup_records,
    build_logs,
    credentials_list,
    global_config,
    job_configs,
    node_configs,
    plugin_list,
    system_log,
    users_roles,
)

CollectorFn = Callable[[JenkinsClient, dict[str, Any]], dict[str, Any]]

REGISTRY: dict[str, CollectorFn] = {
    "JK_SYSTEM_LOG": system_log.collect,
    "JK_AUDIT_TRAIL": audit_trail.collect,
    "JK_GLOBAL_CONFIG": global_config.collect,
    "JK_USERS_ROLES": users_roles.collect,
    "JK_PLUGIN_LIST": plugin_list.collect,
    "JK_JOB_CONFIGS": job_configs.collect,
    "JK_BUILD_LOGS": build_logs.collect,
    "JK_CREDENTIALS_LIST": credentials_list.collect,
    "JK_NODE_CONFIGS": node_configs.collect,
    "JK_BACKUP_RECORDS": backup_records.collect,
}


def get_collector(code: str) -> CollectorFn | None:
    return REGISTRY.get(code)
