"""Business logic for POST /api/v1/integrations/jenkins/configure.

Pipeline:
    1. Resolve organisation (by org_id, falling back to domain_name).
    2. Validate the master_tools row (must be Jenkins + active).
    3. Validate the supplied configuration_data against master_tools.configuration_keys.
    4. Test the Jenkins connection.
    5. Encrypt secret keys + UPSERT into tool_integrations.
    6. Hand back the integration_id so the caller can provision evidence and
       queue the background sync.
"""

from __future__ import annotations

import datetime
import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from core.errors import AppError
from core.security import encrypt_secret, is_encrypted_envelope
from models import MasterTools, Organizations, ToolIntegrations
from services.jenkins.connection import test_connection

JENKINS_TOOL_NAME = "jenkins"
DEFAULT_REQUIRED_KEYS: list[dict[str, Any]] = [
    {"key": "base_url", "required": True, "secret": False},
    {"key": "username", "required": True, "secret": False},
    {"key": "api_token", "required": True, "secret": True},
]


def resolve_organization(
    session: Session,
    *,
    org_id: uuid.UUID | None,
    domain_name: str | None,
) -> Organizations:
    if org_id is not None:
        org = session.get(Organizations, org_id)
        if org is None:
            raise AppError(404, "organization_not_found", f"No organization with id={org_id}.")
        return org

    if not domain_name:
        raise AppError(
            422,
            "organization_lookup_missing",
            "Either org_id or domain_name must be supplied to identify the organisation.",
        )

    org = session.execute(
        select(Organizations).where(Organizations.domain_name == domain_name)
    ).scalar_one_or_none()
    if org is None:
        raise AppError(
            404,
            "organization_not_found",
            f"No organization with domain_name={domain_name!r}.",
        )
    return org


def load_jenkins_master_tool(session: Session, tool_id: uuid.UUID) -> MasterTools:
    tool = session.get(MasterTools, tool_id)
    if tool is None:
        raise AppError(404, "master_tool_not_found", f"No master_tool with id={tool_id}.")
    if not tool.is_active:
        raise AppError(409, "master_tool_inactive", f"master_tool {tool_id} is not active.")
    if not tool.name or tool.name.strip().lower() != JENKINS_TOOL_NAME:
        raise AppError(
            409,
            "master_tool_mismatch",
            f"master_tool {tool_id} is not Jenkins (got name={tool.name!r}).",
        )
    return tool


def _coerce_config_keys(raw: Any) -> list[dict[str, Any]]:
    """Normalise master_tools.configuration_keys into a list of dicts.

    Accepted shapes:
        * ``[{"key": "...", "required": True, "secret": False}, ...]`` (preferred)
        * ``{"base_url": {"required": True, "secret": False}, ...}``
        * ``None`` / empty -> fall back to DEFAULT_REQUIRED_KEYS.
    """
    if not raw:
        return DEFAULT_REQUIRED_KEYS
    if isinstance(raw, list):
        return [item for item in raw if isinstance(item, dict) and item.get("key")]
    if isinstance(raw, dict):
        return [{"key": k, **(v if isinstance(v, dict) else {})} for k, v in raw.items()]
    return DEFAULT_REQUIRED_KEYS


def validate_configuration_data(
    configuration_keys: Any,
    configuration_data: dict[str, Any],
) -> list[dict[str, Any]]:
    """Ensure every required key is present and non-empty. Returns the normalised schema."""
    schema = _coerce_config_keys(configuration_keys)
    missing: list[str] = []
    for spec in schema:
        if not spec.get("required"):
            continue
        key = spec["key"]
        value = configuration_data.get(key)
        if value is None or (isinstance(value, str) and not value.strip()):
            missing.append(key)
    if missing:
        raise AppError(
            422,
            "configuration_keys_missing",
            "Required configuration keys are missing.",
            details={"missing": missing},
        )
    return schema


def _encrypt_secrets(
    configuration_data: dict[str, Any],
    schema: list[dict[str, Any]],
) -> dict[str, Any]:
    """Return a copy of ``configuration_data`` with secret-flagged keys encrypted."""
    secret_keys = {spec["key"] for spec in schema if spec.get("secret")}
    encrypted: dict[str, Any] = {}
    for key, value in configuration_data.items():
        if key in secret_keys and value is not None and not is_encrypted_envelope(value):
            encrypted[key] = encrypt_secret(str(value))
        else:
            encrypted[key] = value
    return encrypted


def upsert_tool_integration(
    session: Session,
    *,
    organization_id: uuid.UUID,
    user_id: uuid.UUID,
    master_tool_id: uuid.UUID,
    configuration_data: dict[str, Any],
    schema: list[dict[str, Any]],
) -> ToolIntegrations:
    """Insert or update the tool_integrations row for (org, master_tool)."""
    existing = session.execute(
        select(ToolIntegrations).where(
            ToolIntegrations.organization_id == organization_id,
            ToolIntegrations.master_tool_id == master_tool_id,
        )
    ).scalar_one_or_none()

    encrypted_config = _encrypt_secrets(configuration_data, schema)
    now = datetime.datetime.utcnow()

    if existing is None:
        integration = ToolIntegrations(
            id=uuid.uuid4(),
            user_id=user_id,
            organization_id=organization_id,
            master_tool_id=master_tool_id,
            is_active=True,
            configuration_data=encrypted_config,
            created_at=now,
            updated_at=now,
        )
        session.add(integration)
    else:
        existing.user_id = user_id
        existing.configuration_data = encrypted_config
        existing.is_active = True
        existing.updated_at = now
        integration = existing

    session.flush()
    return integration


def configure_jenkins(
    session: Session,
    *,
    org_id: uuid.UUID | None,
    user_id: uuid.UUID,
    tool_id: uuid.UUID,
    domain_name: str | None,
    configuration_data: dict[str, Any],
) -> tuple[ToolIntegrations, Organizations, MasterTools, list[dict[str, Any]]]:
    """Full /configure pipeline. Returns the integration + supporting context."""
    organization = resolve_organization(session, org_id=org_id, domain_name=domain_name)
    master_tool = load_jenkins_master_tool(session, tool_id=tool_id)
    schema = validate_configuration_data(master_tool.configuration_keys, configuration_data)
    test_connection(configuration_data)
    integration = upsert_tool_integration(
        session,
        organization_id=organization.id,
        user_id=user_id,
        master_tool_id=master_tool.id,
        configuration_data=configuration_data,
        schema=schema,
    )
    return integration, organization, master_tool, schema
