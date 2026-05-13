"""Request and response Pydantic models for the CrowdStrike Falcon endpoint."""

from __future__ import annotations

import uuid
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CrowdStrikeFalconConfigureRequest(BaseModel):
    """Payload for POST /api/v1/integrations/crowdstrike_falcon/configure.

    ``org_id`` may be empty / null. When absent we resolve the organisation by
    ``domain_name`` (organizations.domain_name is unique).
    """

    model_config = ConfigDict(extra="ignore")

    org_id: Optional[uuid.UUID] = Field(default=None)
    user_id: uuid.UUID
    tool_id: uuid.UUID
    domain_name: Optional[str] = Field(
        default=None,
        description="Organisation domain_name (used when org_id is missing).",
    )
    configuration_data: dict[str, Any] = Field(default_factory=dict)

    @field_validator("org_id", mode="before")
    @classmethod
    def _empty_org_id_to_none(cls, value: Any) -> Any:
        if value in ("", None):
            return None
        return value

    @field_validator("domain_name", mode="before")
    @classmethod
    def _trim_domain(cls, value: Any) -> Any:
        if isinstance(value, str):
            value = value.strip()
            return value or None
        return value


class CrowdStrikeFalconConfigureResponse(BaseModel):
    integration_id: uuid.UUID
    organization_id: uuid.UUID
    master_tool_id: uuid.UUID
    evidences_provisioned: int
    sync_status: str = "pending"
    message: str = "CrowdStrike Falcon integration configured. Evidence sync queued."
