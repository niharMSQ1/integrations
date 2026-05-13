"""FastAPI app entrypoint.

Run with: ``uvicorn main:app --reload``
"""

from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.requests import Request

from api.v1.integrations.crowdstrike_falcon import router as crowdstrike_falcon_router
from api.v1.integrations.jenkins import router as jenkins_router
from core.errors import AppError, app_error_handler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s :: %(message)s",
)

app = FastAPI(
    title="GRC Tool Integrations API",
    version="0.1.0",
    description="Endpoints for configuring tool integrations and syncing evidence.",
)

app.add_exception_handler(AppError, app_error_handler)


@app.exception_handler(RequestValidationError)
async def _validation_exception_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={
            "error": "validation_error",
            "message": "Request payload failed validation.",
            "details": exc.errors(),
        },
    )


@app.get("/health", tags=["meta"])
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(jenkins_router)
app.include_router(crowdstrike_falcon_router)
