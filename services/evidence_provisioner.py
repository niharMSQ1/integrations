"""Idempotent provisioning of org_evidence rows for a given org + master_tool.

The link between evidence_master_templates (tool-specific, holds api_endpoint)
and evidence_masters (the cross-tool evidence catalog) is by ``name`` - the
previously-used ``code`` column on evidence_masters has been dropped.
"""

from __future__ import annotations

import datetime
import uuid
from dataclasses import dataclass
from typing import Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session

from models import (
    EvidenceMasters,
    EvidenceMasterTemplates,
    EvidenceTemplateMappings,
    OrgEvidence,
)


@dataclass
class TemplateProvisioning:
    template: EvidenceMasterTemplates
    evidence_master: EvidenceMasters
    org_evidence: OrgEvidence
    created: bool


def list_active_templates(
    session: Session,
    *,
    master_tool_id: uuid.UUID,
) -> list[EvidenceMasterTemplates]:
    """Return all active evidence_master_templates linked to this tool."""
    rows = session.execute(
        select(EvidenceMasterTemplates)
        .join(
            EvidenceTemplateMappings,
            EvidenceTemplateMappings.evidence_master_template_id == EvidenceMasterTemplates.id,
        )
        .where(
            EvidenceTemplateMappings.master_tool_id == master_tool_id,
            EvidenceMasterTemplates.is_active.is_(True),
        )
        .order_by(EvidenceMasterTemplates.code)
    ).scalars().all()
    return list(rows)


def _find_evidence_master_by_name(session: Session, name: str) -> EvidenceMasters | None:
    return session.execute(
        select(EvidenceMasters).where(EvidenceMasters.name == name)
    ).scalar_one_or_none()


def _find_org_evidence(
    session: Session,
    *,
    org_id: uuid.UUID,
    evidence_master_id: uuid.UUID,
) -> OrgEvidence | None:
    return session.execute(
        select(OrgEvidence).where(
            OrgEvidence.org_id == org_id,
            OrgEvidence.evidence_master_id == evidence_master_id,
        )
    ).scalar_one_or_none()


def provision_org_evidences(
    session: Session,
    *,
    org_id: uuid.UUID,
    master_tool_id: uuid.UUID,
    templates: Iterable[EvidenceMasterTemplates] | None = None,
) -> list[TemplateProvisioning]:
    """Create (or skip) an org_evidence row per active template for this org."""
    template_rows = list(templates) if templates is not None else list_active_templates(
        session, master_tool_id=master_tool_id
    )

    now = datetime.datetime.utcnow()
    results: list[TemplateProvisioning] = []

    for template in template_rows:
        evidence_master = _find_evidence_master_by_name(session, template.name)
        if evidence_master is None:
            # Master catalogue is missing the corresponding row; skip so we
            # don't leave an org_evidence with a NULL evidence_master_id.
            continue

        existing = _find_org_evidence(
            session,
            org_id=org_id,
            evidence_master_id=evidence_master.id,
        )
        if existing is not None:
            results.append(
                TemplateProvisioning(
                    template=template,
                    evidence_master=evidence_master,
                    org_evidence=existing,
                    created=False,
                )
            )
            continue

        new_oe = OrgEvidence(
            id=uuid.uuid4(),
            org_id=org_id,
            evidence_master_id=evidence_master.id,
            name=template.name,
            description=template.description,
            created_at=now,
            updated_at=now,
        )
        session.add(new_oe)
        session.flush()
        results.append(
            TemplateProvisioning(
                template=template,
                evidence_master=evidence_master,
                org_evidence=new_oe,
                created=True,
            )
        )

    return results
