"""POST /api/v1/integrations/jenkins/configure - first-time Jenkins setup."""

from __future__ import annotations

import logging

from fastapi import APIRouter, BackgroundTasks, Depends, status
from sqlalchemy.orm import Session

from db import get_db
from schemas.jenkins import JenkinsConfigureRequest, JenkinsConfigureResponse
from services.evidence_provisioner import provision_org_evidences
from services.integration_service import configure_jenkins
from workers.tasks import run_initial_jenkins_sync

log = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/integrations/jenkins", tags=["integrations:jenkins"])


@router.post(
    "/configure",
    response_model=JenkinsConfigureResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def configure_jenkins_endpoint(
    payload: JenkinsConfigureRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> JenkinsConfigureResponse:
    integration, organization, master_tool, _schema = configure_jenkins(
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
        "Jenkins integration %s configured for org=%s with %d evidence rows",
        integration.id,
        organization.id,
        len(provisioned),
    )

    background_tasks.add_task(run_initial_jenkins_sync, integration.id)

    return JenkinsConfigureResponse(
        integration_id=integration.id,
        organization_id=organization.id,
        master_tool_id=master_tool.id,
        evidences_provisioned=sum(1 for r in provisioned if r.created),
        sync_status="pending",
    )
