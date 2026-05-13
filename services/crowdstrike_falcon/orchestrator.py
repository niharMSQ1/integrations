"""Drives evidence collection for a single CrowdStrike Falcon integration.

Iterates the active templates, invokes the matching collector, and UPSERTs the
result into org_integration_data.data_source. Per-template failures are
captured in the envelope (status="error") so partial syncs are still useful.
"""

from __future__ import annotations

import datetime
import logging
import uuid
from dataclasses import dataclass
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from core.security import decrypt_secret, is_encrypted_envelope
from models import (
    EvidenceMasterTemplates,
    EvidenceTemplateMappings,
    OrgEvidence,
    OrgIntegrationData,
    ToolIntegrations,
)

from .client import CrowdStrikeFalconClient
from .collectors import get_collector
from .collectors._common import envelope

log = logging.getLogger(__name__)


@dataclass
class TemplateResult:
    template_code: str
    template_name: str
    org_evidence_id: uuid.UUID | None
    status: str
    reason: str | None = None


def _decrypt_config(stored: dict[str, Any]) -> dict[str, Any]:
    decrypted: dict[str, Any] = {}
    for key, value in (stored or {}).items():
        if is_encrypted_envelope(value):
            decrypted[key] = decrypt_secret(value)
        else:
            decrypted[key] = value
    return decrypted


def _template_to_dict(template: EvidenceMasterTemplates) -> dict[str, Any]:
    return {
        "id": str(template.id),
        "code": template.code,
        "name": template.name,
        "description": template.description,
        "api_endpoint": template.api_endpoint,
        "expected_frequency": template.expected_frequency,
    }


def _upsert_integration_data(
    session: Session,
    *,
    org_evidence_id: uuid.UUID,
    data_source: dict[str, Any],
) -> None:
    existing = session.execute(
        select(OrgIntegrationData).where(
            OrgIntegrationData.org_evidence_id == org_evidence_id
        )
    ).scalar_one_or_none()
    now = datetime.datetime.utcnow()
    if existing is None:
        session.add(
            OrgIntegrationData(
                id=uuid.uuid4(),
                org_evidence_id=org_evidence_id,
                data_source=data_source,
                created_at=now,
                updated_at=now,
            )
        )
    else:
        existing.data_source = data_source
        existing.updated_at = now


def run_integration_sync(
    session: Session,
    *,
    integration_id: uuid.UUID,
) -> list[TemplateResult]:
    integration = session.get(ToolIntegrations, integration_id)
    if integration is None:
        log.warning("tool_integration %s not found - skipping sync", integration_id)
        return []

    config = _decrypt_config(integration.configuration_data or {})
    base_url = config.get("base_url") or "https://api.crowdstrike.com"
    client_id = config.get("client_id")
    client_secret = config.get("client_secret")
    verify_ssl = bool(config.get("verify_ssl", True))

    if not base_url or not client_id or not client_secret:
        log.error("integration %s missing required config keys", integration_id)
        return []

    templates = session.execute(
        select(EvidenceMasterTemplates)
        .join(
            EvidenceTemplateMappings,
            EvidenceTemplateMappings.evidence_master_template_id == EvidenceMasterTemplates.id,
        )
        .where(
            EvidenceTemplateMappings.master_tool_id == integration.master_tool_id,
            EvidenceMasterTemplates.is_active.is_(True),
        )
        .order_by(EvidenceMasterTemplates.code)
    ).scalars().all()

    results: list[TemplateResult] = []

    with CrowdStrikeFalconClient(
        base_url=base_url,
        client_id=client_id,
        client_secret=client_secret,
        verify_ssl=verify_ssl,
    ) as client:
        for template in templates:
            tpl_dict = _template_to_dict(template)
            collector = get_collector(template.code)

            if collector is None:
                payload = envelope(
                    tpl_dict,
                    status="no_collector",
                    reason=f"No collector registered for template code {template.code!r}.",
                )
                status, reason = "no_collector", payload.get("reason")
            else:
                try:
                    payload = collector(client, tpl_dict)
                    status = payload.get("status", "ok")
                    reason = payload.get("reason")
                except Exception as exc:
                    log.exception(
                        "collector %s failed for integration %s",
                        template.code,
                        integration_id,
                    )
                    payload = envelope(
                        tpl_dict,
                        status="error",
                        reason=f"{type(exc).__name__}: {exc}",
                    )
                    status, reason = "error", payload["reason"]

            org_evidence = session.execute(
                select(OrgEvidence).where(
                    OrgEvidence.org_id == integration.organization_id,
                    OrgEvidence.name == template.name,
                )
            ).scalar_one_or_none()

            if org_evidence is None:
                results.append(
                    TemplateResult(
                        template_code=template.code,
                        template_name=template.name,
                        org_evidence_id=None,
                        status="org_evidence_missing",
                        reason="No org_evidence row for this template; was provisioning skipped?",
                    )
                )
                continue

            _upsert_integration_data(
                session,
                org_evidence_id=org_evidence.id,
                data_source=payload,
            )
            results.append(
                TemplateResult(
                    template_code=template.code,
                    template_name=template.name,
                    org_evidence_id=org_evidence.id,
                    status=status,
                    reason=reason,
                )
            )

    session.commit()
    return results
