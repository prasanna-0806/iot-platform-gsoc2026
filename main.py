"""
main.py - FastAPI application: routing, auth middleware, and ingestion logic.
"""

import json
from datetime import datetime, timezone

from fastapi import FastAPI, Header, HTTPException, status, Depends
from fastapi.responses import JSONResponse

from database import init_db, get_device_by_api_key, insert_telemetry
from models import OceanicSensorPayload, IngestResponse

# ---------------------------------------------------------------------------
# App initialisation
# ---------------------------------------------------------------------------

app = FastAPI(
    title="Minimal IoT Cloud Platform – Telemetry Ingestion Engine",
    description=(
        "GSoC 2026 micro-prototype for the Catrobat Minimal Open-Source IoT "
        "Cloud Platform. Demonstrates secure API-key authentication and "
        "complex telemetry ingestion for Oceanic Environmental Sensor Nodes."
    ),
    version="0.1.0",
)


@app.on_event("startup")
def on_startup():
    """Initialise the SQLite database and inject seed data on first run."""
    init_db()


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def _authenticate(api_key: str | None):
    """
    Validate the x-api-key header against the devices table.
    Raises HTTP 401 if the key is missing or not found.
    Returns the matching device Row on success.
    """
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing x-api-key header.",
            headers={"WWW-Authenticate": "ApiKey"},
        )

    device = get_device_by_api_key(api_key)
    if device is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key.",
            headers={"WWW-Authenticate": "ApiKey"},
        )

    return device


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

def _get_device(x_api_key: str | None = Header(default=None)):
    """FastAPI dependency — runs before Pydantic body validation."""
    return _authenticate(x_api_key)


@app.post(
    "/ingest",
    response_model=IngestResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Ingest a telemetry reading from an authenticated sensor node",
)
def ingest_telemetry(
    payload: OceanicSensorPayload,
    device=Depends(_get_device),
):
    """
    **Authentication:** Pass the device's secret token in the `x-api-key` header.

    **On success (201):** The payload is persisted to the `telemetry` table and
    a structured confirmation is returned.

    **On failure (401):** The key is missing or does not match any registered device.
    """
    # 1. Determine authoritative timestamp ----------------------------------
    ingested_at = datetime.now(timezone.utc)
    timestamp   = payload.recorded_at or ingested_at

    # 3. Serialise the payload to JSON for storage --------------------------
    payload_json = payload.model_dump_json()

    # 4. Persist to SQLite --------------------------------------------------
    record_id = insert_telemetry(
        device_id=device["id"],
        timestamp=timestamp.isoformat(),
        payload_json=payload_json,
    )

    # 5. Return structured confirmation ------------------------------------
    return IngestResponse(
        status="success",
        message=f"Telemetry record #{record_id} stored for device '{device['name']}'.",
        record_id=record_id,
        device_id=device["id"],
        ingested_at=ingested_at,
    )


@app.get("/health", summary="Health check")
def health():
    """Simple liveness probe."""
    return {"status": "ok"}