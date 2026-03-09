# Project Aether

Project Aether is a FastAPI-based Air Quality Monitoring System backend for a 15-sensor IoT network in the Netherlands. This repository contains the assignment specification and starter skeleton.

## Getting started

1. Create a virtual environment and activate it (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Copy the `items/historical_readings.csv` file into `data/historical_readings.csv`:

```powershell
mkdir data
copy items\historical_readings.csv data\historical_readings.csv
```

3. Create the `data/readings.json` file (used for runtime persistence):

```powershell
echo [] > data\readings.json
```

4. Run the app:

```powershell
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## What I added
- Minimal app skeleton (`main.py`) with two endpoints: `/` and `/status`, plus `/ingest`.
- Core modules: `models.py`, `sensor.py`, `sensor_manager.py`, `dependencies.py`, `persistence.py`, `data_cleaning.py`.
- Project metadata: `requirements.txt`, `README.md`, `.gitignore`, `data/readings.json`.

## TODOs (short term)
- Implement all endpoints listed in assignment spec (`/map`, `/history/{sensor_id}`, `/distribution/{year}/{month}`, etc.)
- Add detailed tests
- Add visualizations and plotting modules
- Add CI / Dockerfile if needed
