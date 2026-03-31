"""
models.py - Pydantic schemas for request validation and API responses.
"""

from __future__ import annotations
from datetime import datetime, timezone
from typing import List, Optional
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Nested schemas for the Oceanic Environmental Sensor Node payload
# ---------------------------------------------------------------------------

class Coordinates(BaseModel):
    """Geographic + depth position of the sensor node."""
    lat: float = Field(..., ge=-90,  le=90,  description="Latitude in decimal degrees")
    lng: float = Field(..., ge=-180, le=180, description="Longitude in decimal degrees")
    depth: float = Field(..., ge=0, description="Depth below sea surface in metres")


class FluidMetrics(BaseModel):
    """
    Measurements related to hydrocarbon / chemical plume detection.
    All thickness values are in millimetres; density in kg/m³;
    flow_velocity in m/s.
    """
    oil_layer_thickness_mm:      float = Field(..., ge=0)
    chemical_layer_thickness_mm: float = Field(..., ge=0)
    density_kg_m3:               float = Field(..., gt=0)
    flow_velocity_ms:            float = Field(...)


class OceanicSensorPayload(BaseModel):
    """
    Top-level payload schema.
    This is what every IoT device must POST to /ingest.
    """
    node_id: str = Field(..., min_length=3, description="Unique identifier of the sensor node")
    coordinates: Coordinates
    polygon_network_status: List[str] = Field(
        ...,
        description="List of directly connected neighbour node IDs in the mesh network"
    )
    fluid_metrics: FluidMetrics
    # Timestamp is optional in the payload; server fills it in if absent.
    recorded_at: Optional[datetime] = Field(
        default=None,
        description="ISO-8601 timestamp from the device. Server UTC time used if omitted."
    )


# ---------------------------------------------------------------------------
# API response schemas
# ---------------------------------------------------------------------------

class IngestResponse(BaseModel):
    status:     str
    message:    str
    record_id:  int
    device_id:  str
    ingested_at: datetime
