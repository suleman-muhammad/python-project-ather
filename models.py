from pydantic import BaseModel, Field
from typing import Dict, Optional


class IngestRequest(BaseModel):
    sensor_id: str = Field(..., min_length=1)
    readings: Dict[str, float]


class IngestResponse(BaseModel):
    status: str
    message: str
    sensor_id: str
    timestamp: str


class StatusResponse(BaseModel):
    status: str
    uptime_seconds: int
    active_sensors: int
    total_readings: int
    last_update: Optional[str]


class ErrorResponse(BaseModel):
    error: str

    