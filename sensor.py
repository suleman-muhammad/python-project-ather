from typing import Dict, Optional


class SensorInfo:
    def __init__(self, sensor_id: str, latitude: float, longitude: float, metadata: Dict[str, str]):
        self.id = sensor_id
        self.latitude = latitude
        self.longitude = longitude
        self.metadata = metadata
        self.last_reading: Optional[Dict[str, float]] = None
        self.last_update: Optional[str] = None

    def to_dict(self):
        return {
            "id": self.id,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "metadata": self.metadata,
            "last_reading": self.last_reading,
            "last_update": self.last_update,
        }


class SensorReading:
    def __init__(self, sensor_id: str, readings: Dict[str, float], timestamp: str):
        self.sensor_id = sensor_id
        self.readings = readings
        self.timestamp = timestamp

    def to_dict(self):
        return {"sensor_id": self.sensor_id, "readings": self.readings, "timestamp": self.timestamp}

