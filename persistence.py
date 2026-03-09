import json
import os
from typing import Any, List
from pathlib import Path

import pandas as pd

from datetime import datetime

from sensor import SensorReading


class Persistence:
    def __init__(self, storage_file: str, historical_file: str = None):
        self.storage_file = Path(storage_file)
        self.historical_file = Path(historical_file) if historical_file else None
        self._ensure_storage()

    def _ensure_storage(self):
        if not self.storage_file.parent.exists():
            self.storage_file.parent.mkdir(parents=True, exist_ok=True)
        if not self.storage_file.exists():
            self.storage_file.write_text("[]")

    def append_reading(self, reading: SensorReading) -> None:
        data = self._read_all()
        data.append(reading.to_dict())
        temp = self.storage_file.with_suffix(".tmp")
        temp.write_text(json.dumps(data, indent=2))
        temp.replace(self.storage_file)

    def _read_all(self) -> List[Any]:
        try:
            with self.storage_file.open("r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []

    def load_historical_df(self) -> pd.DataFrame:
        # Prefer direct historical_file path, but fall back to items/historical_readings.csv
        p = self.historical_file
        if p is None or not p.exists():
            alt = Path(__file__).parent / "items" / "historical_readings.csv"
            if alt.exists():
                p = alt
        # If CSV exists but has only a header row, try the items copy as fallback
        if p and p.exists():
            try:
                with p.open("r", encoding="utf-8") as f:
                    lines = f.readlines()
                if len(lines) <= 1:
                    alt = Path(__file__).parent / "items" / "historical_readings.csv"
                    if alt.exists():
                        p = alt
            except Exception:
                pass
        if p is None or not p.exists():
            raise FileNotFoundError("Historical readings CSV not found")
        df = pd.read_csv(p, parse_dates=["timestamp"])  # parse dates
        return df

    def stats_from_historical(self) -> dict:
        df = self.load_historical_df()
        return {
            "rows_total": len(df),
            "start": str(df["timestamp"].min()),
            "end": str(df["timestamp"].max()),
        }
