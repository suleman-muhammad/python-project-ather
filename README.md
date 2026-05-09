# Project Aether 🌍

A RESTful API backend for an Air Quality Monitoring System, built with FastAPI. Designed to manage a 15-sensor IoT network across the Netherlands, handling real-time data ingestion, historical analysis, and pollutant classification.

## 🚀 Quick Start

```bash
# Clone and setup
git clone https://github.com/suleman-muhammad/python-project-ather
cd python-project-ather

# Create virtual environment
python -m venv .venv
source .venv/bin/activate        # Linux/Mac
.\.venv\Scripts\Activate.ps1     # Windows PowerShell

# Install dependencies
pip install -r requirements.txt

# Setup data directory
mkdir data
cp items/historical_readings.csv data/historical_readings.csv
echo [] > data/readings.json

# Run the server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

API docs available at `http://localhost:8000/docs` (Swagger UI)

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Welcome page |
| GET | `/status` | System health, uptime, active sensors, total readings |
| POST | `/ingest` | Submit sensor readings with validation |

## 🏗️ Architecture

```
main.py              → FastAPI app, route definitions
models.py            → Pydantic request/response schemas (IngestRequest, StatusResponse)
sensor.py            → SensorInfo and SensorReading domain models
sensor_manager.py    → Core service: sensor registry, data ingestion, WKT coordinate parsing
dependencies.py      → Singleton dependency injection for SensorManager
persistence.py       → JSON file storage with atomic writes, CSV historical data loading via pandas
data_cleaning.py     → Validation, outlier removal, threshold categorization, aggregation
config/              → Server and sensor configuration (JSON)
scripts/             → Test suite using FastAPI TestClient
```

## ⚙️ Engineering Decisions

- **Pydantic Validation** — All incoming API requests are validated through Pydantic models with type constraints and field-level rules, rejecting malformed data before it reaches the service layer.
- **Singleton Dependency Injection** — `SensorManager` is initialized once at startup and injected into route handlers via FastAPI's `Depends()`, avoiding repeated initialization and keeping routes stateless.
- **Atomic File Writes** — Readings are persisted by writing to a `.tmp` file first, then replacing the original, preventing data corruption on crash or concurrent writes.
- **Data Cleaning Pipeline** — Historical sensor data is cleaned through a multi-step pipeline: dropping invalid rows, coercing types, removing negative values, filtering outliers (pm25 > 500), and categorizing readings into Safe/Moderate/Unhealthy/Dangerous thresholds.
- **WKT Coordinate Parsing** — Sensor locations stored in WKT format (`POINT(lon lat)`) are parsed using regex with range validation before registration.

## 🧪 Testing

```bash
python scripts/test_basic.py
```

Tests cover endpoint responses, known/unknown sensor ingestion, and status reporting using FastAPI's `TestClient`.

## 🛠️ Tech Stack

- **Framework:** FastAPI
- **Validation:** Pydantic
- **Data Processing:** pandas
- **Server:** Uvicorn
- **Persistence:** JSON (runtime), CSV (historical)