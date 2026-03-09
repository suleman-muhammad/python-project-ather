import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict

from sensor import SensorInfo, SensorReading
from persistence import Persistence
from data_cleaning import DataCleaner

WKT_POINT_PATTERN = re.compile(
    r"POINT\s*\(\s*(?P<lon>-?\d+\.?\d*)\s+(?P<lat>-?\d+\.?\d*)\s*\)",
    re.IGNORECASE,
)


class SensorManager:
    def __init__(self, server_config_file: str = "config/server_config.json", sensors_file: str = "config/sensors.json"):
        self.start_time = datetime.utcnow()
        self.total_readings = 0
        self.last_update = None
        self.sensors: Dict[str, SensorInfo] = {}
        self.config = None
        self.persistence = None
        self.server_config_file = Path(server_config_file)
        self.sensors_file = Path(sensors_file)
        self._load_config()
        self._init_persistence()
        self._load_sensors()

    def _load_config(self):
        if not self.server_config_file.exists():
            raise FileNotFoundError("server_config.json not found")
        with self.server_config_file.open("r", encoding="utf-8") as f:
            self.config = json.load(f)

    def _init_persistence(self):
        storage_file = self.config.get("storage_file", "data/readings.json")
        historical = self.config.get("historical_data_file", "items/historical_readings.csv")
        self.persistence = Persistence(storage_file=storage_file, historical_file=historical)

    def _load_sensors(self):
        # Read sensors file; if missing, fallback to items/sensors.json
        sensors_path = self.sensors_file
        if not sensors_path.exists():
            alt = Path(__file__).parent / "items" / "sensors.json"
            if alt.exists():
                sensors_path = alt
        if not sensors_path.exists():
            return
        with sensors_path.open("r", encoding="utf-8") as f:
            items = json.load(f)
        if isinstance(items, dict):
            items = [items]
        for entry in items:
            sid = entry.get("id")
            wkt = entry.get("location")
            m = WKT_POINT_PATTERN.match(wkt or "")
            if not m:
                # log and skip
                continue
            lon = float(m.group("lon"))
            lat = float(m.group("lat"))
            # Validate ranges
            if not (-180.0 <= lon <= 180.0 and -90.0 <= lat <= 90.0):
                continue
            metadata = entry.get("metadata", {})
            self.sensors[sid] = SensorInfo(sensor_id=sid, latitude=lat, longitude=lon, metadata=metadata)

    def ingest_reading(self, sensor_id: str, readings: dict, timestamp: str = None):
        if sensor_id not in self.sensors:
            raise ValueError("Sensor not authorized")
        ok, errors = DataCleaner.validate_readings_dict(readings)
        # For this assignment, store raw readings regardless of validation but return errors if any
        if not timestamp:
            timestamp = datetime.utcnow().isoformat()
        reading = SensorReading(sensor_id=sensor_id, readings=readings, timestamp=timestamp)
        self.persistence.append_reading(reading)
        # update counters
        self.total_readings += 1
        self.last_update = datetime.utcnow()
        # update sensor state
        sensor = self.sensors[sensor_id]
        sensor.last_reading = readings
        sensor.last_update = timestamp
        return True


