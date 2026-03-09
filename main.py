from fastapi import FastAPI, HTTPException, status, Depends
from fastapi.responses import HTMLResponse
from datetime import datetime
import asyncio
import json
from typing import Any

from dependencies import get_sensor_manager
from models import IngestRequest, IngestResponse, StatusResponse

app = FastAPI(title="Project Aether")

@app.get("/", response_class=HTMLResponse)
def welcome() -> str:
    html_content = "<html><body><h1>Welcome to Project Aether</h1>" \
                   "<p>Use /docs for API documentation.</p></body></html>"
    return HTMLResponse(content=html_content)

@app.get("/status", response_model=StatusResponse)
def status(sensor_manager=Depends(get_sensor_manager)) -> StatusResponse:
    return StatusResponse(
        status="healthy",
        uptime_seconds=int((datetime.utcnow() - sensor_manager.start_time).total_seconds()),
        active_sensors=len(sensor_manager.sensors),
        total_readings=sensor_manager.total_readings,
        last_update=sensor_manager.last_update.isoformat() if sensor_manager.last_update else None,
    )

@app.post("/ingest", response_model=IngestResponse)
def ingest(payload: IngestRequest, sensor_manager=Depends(get_sensor_manager)) -> IngestResponse:
    try:
        sensor_manager.ingest_reading(payload.sensor_id, payload.readings)
        return IngestResponse(status="ok", message="Ingested", sensor_id=payload.sensor_id, timestamp=datetime.utcnow().isoformat())
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

# Lifespan - initialize sensor manager
@app.on_event("startup")
def startup_event():
    # Trigger sensor_manager initialization via dependency provider
    # The provider will create a singleton
    from dependencies import init_sensor_manager
    asyncio.get_event_loop().run_until_complete(init_sensor_manager())


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
