from fastapi.testclient import TestClient
import asyncio
import importlib

# Initialize sensor manager
deps = importlib.import_module('dependencies')
asyncio.get_event_loop().run_until_complete(deps.init_sensor_manager())
from main import app
client = TestClient(app)
print('GET / ->', client.get('/').status_code)
print('GET /status ->', client.get('/status').status_code, client.get('/status').json())
# Test ingest with known sensor
payload = {'sensor_id': 'sensor_amsterdam_001', 'readings': {'pm25': 10.0}}
print('POST /ingest known sensor ->', client.post('/ingest', json=payload).status_code, client.post('/ingest', json=payload).json())
# Test ingest with unknown sensor
payload = {'sensor_id': 'sensor_unknown', 'readings': {'pm25': 10.0}}
print('POST /ingest unknown sensor ->', client.post('/ingest', json=payload).status_code, client.post('/ingest', json=payload).json())
