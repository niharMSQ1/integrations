"""POST /api/v1/integrations/crowdstrike_falcon/configure - first-time setup."""

from __future__ import annotations

import logging

from fastapi import APIRouter, BackgroundTasks, Depends, status
from sqlalchemy.orm import Session

from db import get_db
from schemas.crowdstrike_falcon import (
    CrowdStrikeFalconConfigureRequest,
    CrowdStrikeFalconConfigureResponse,
)
from services.evidence_provisioner import provision_org_evidences
from services.integration_service import configure_crowdstrike_falcon
from workers.tasks import run_initial_crowdstrike_falcon_sync

log = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/integrations/crowdstrike_falcon",
    tags=["integrations:crowdstrike_falcon"],
)


@router.post(
    "/configure",
    response_model=CrowdStrikeFalconConfigureResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def configure_crowdstrike_falcon_endpoint(
    payload: CrowdStrikeFalconConfigureRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> CrowdStrikeFalconConfigureResponse:
    integration, organization, master_tool, _schema = configure_crowdstrike_falcon(
        db,
        org_id=payload.org_id,
        user_id=payload.user_id,
        tool_id=payload.tool_id,
        domain_name=payload.domain_name,
        configuration_data=payload.configuration_data,
    )

    provisioned = provision_org_evidences(
        db,
        org_id=organization.id,
        master_tool_id=master_tool.id,
    )

    db.commit()
    log.info(
        "CrowdStrike Falcon integration %s configured for org=%s with %d evidence rows",
        integration.id,
        organization.id,
        len(provisioned),
    )

    background_tasks.add_task(run_initial_crowdstrike_falcon_sync, integration.id)

    return CrowdStrikeFalconConfigureResponse(
        integration_id=integration.id,
        organization_id=organization.id,
        master_tool_id=master_tool.id,
        evidences_provisioned=sum(1 for r in provisioned if r.created),
        sync_status="pending",
    )
