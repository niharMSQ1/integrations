"""Background entrypoints scheduled from FastAPI routes.

These functions are intentionally side-effect-only (no return value used by
the caller). They open their own DB session because BackgroundTasks runs
after the request session is closed.
"""

from __future__ import annotations

import logging
import uuid

from db import SessionLocal
from services.jenkins.orchestrator import run_integration_sync

log = logging.getLogger(__name__)


def run_initial_jenkins_sync(integration_id: uuid.UUID) -> None:
    """Collect evidence for a freshly-configured Jenkins integration."""
    session = SessionLocal()
    try:
        results = run_integration_sync(session, integration_id=integration_id)
        summary = {r.template_code: r.status for r in results}
        log.info(
            "initial Jenkins sync finished for integration=%s results=%s",
            integration_id,
            summary,
        )
    except Exception:
        log.exception(
            "initial Jenkins sync failed for integration=%s", integration_id
        )
        session.rollback()
    finally:
        session.close()
