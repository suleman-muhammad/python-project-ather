from typing import Optional
from sensor_manager import SensorManager

_sensor_manager: Optional[SensorManager] = None

async def init_sensor_manager(server_config_file: str = "config/server_config.json", sensors_file: str = "config/sensors.json"):
	global _sensor_manager
	if _sensor_manager is None:
		_sensor_manager = SensorManager(server_config_file=server_config_file, sensors_file=sensors_file)
	return _sensor_manager

def get_sensor_manager() -> SensorManager:
	if _sensor_manager is None:
		# lazy init with defaults
		raise RuntimeError("SensorManager not initialised. Call init_sensor_manager first")
	return _sensor_manager
