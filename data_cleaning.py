import pandas as pd


class DataCleaner:
    @staticmethod
    def clean_historical_df(df: pd.DataFrame) -> pd.DataFrame:
        # Drop rows missing sensor_id or timestamp
        df = df.dropna(subset=["sensor_id", "timestamp"])
        # Ensure timestamp is datetime
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        df = df.dropna(subset=["timestamp"])  # drop rows with invalid timestamps
        # Remove negative pollutant values
        for col in ["pm25", "pm10", "no2", "o3"]:
            if col in df.columns:
                df = df[df[col] >= 0]
        # Remove extreme outliers for pm25 > 500
        if "pm25" in df.columns:
            df = df[df["pm25"] <= 500]
        # Reset index
        df = df.reset_index(drop=True)
        return df

    @staticmethod
    def validate_readings_dict(readings: dict) -> (bool, list):
        errors = []
        for k, v in readings.items():
            if not isinstance(v, (int, float)):
                errors.append(f"{k} not numeric")
            if isinstance(v, (int, float)) and v < 0:
                errors.append(f"{k} negative")
        return (len(errors) == 0, errors)

    @staticmethod
    def clean_readings_batch(df: pd.DataFrame) -> pd.DataFrame:
        """Vectorized cleaning for a batch DataFrame of readings.

        - Drop rows missing critical fields `sensor_id` or `timestamp`
        - Convert timestamp to datetime
        - Convert pollutant columns to numeric (coerce errors)
        - Drop rows where pollutant values are NaN after coercion
        - Drop rows with negative pollutant values
        - Filter pm25 > 500 (extreme outliers)
        """
        df = df.copy()
        # Drop critical NAs
        df = df.dropna(subset=["sensor_id", "timestamp"]).copy()
        # Ensure datetime
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        df = df.dropna(subset=["timestamp"]).copy()
        pollutant_cols = [c for c in ["pm25", "pm10", "no2", "o3"] if c in df.columns]
        # Convert pollutant columns to numeric types
        for col in pollutant_cols:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        # Drop rows with any pollutant NaN (these are invalid)
        if pollutant_cols:
            df = df.dropna(subset=pollutant_cols)
        # Remove negative pollutant values and extreme outliers
        for col in pollutant_cols:
            df = df[df[col] >= 0]
        if "pm25" in pollutant_cols:
            df = df[df["pm25"] <= 500]
        return df.reset_index(drop=True)

    @staticmethod
    def aggregate_by_sensor(df: pd.DataFrame, freq: str = None) -> pd.DataFrame:
        """Aggregate pollutant statistics by sensor.

        If freq is provided (pandas frequency string like 'H' for hourly), resample each sensor's time series
        and compute mean. Otherwise, compute per-sensor summary statistics.
        Returns a DataFrame with multi-index (sensor_id, stat) or sensor_id rows.
        """
        if freq and "timestamp" in df.columns:
            # Ensure timestamp is datetime and index is timestamp
            df = df.copy()
            df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
            df = df.dropna(subset=["timestamp"])  # ensure timestamps valid
            pollutant_cols = [c for c in ["pm25", "pm10", "no2", "o3"] if c in df.columns]
            resampled = []
            for sensor, g in df.groupby("sensor_id"):
                g2 = g.set_index("timestamp").resample(freq)[pollutant_cols].mean()
                g2["sensor_id"] = sensor
                resampled.append(g2.reset_index())
            if not resampled:
                return pd.DataFrame()
            return pd.concat(resampled, ignore_index=True)
        else:
            pollutant_cols = [c for c in ["pm25", "pm10", "no2", "o3"] if c in df.columns]
            if not pollutant_cols:
                return pd.DataFrame()
            agg = df.groupby("sensor_id")[pollutant_cols].agg(["mean", "median", "min", "max", "std"])
            return agg

    @staticmethod
    def filter_by_threshold(df: pd.DataFrame, pollutant: str, min_value: float = None, max_value: float = None) -> pd.DataFrame:
        """Return rows where pollutant is within [min_value, max_value] range. If min/max are None they are ignored.
        This operates vectorized on DataFrame.
        """
        if pollutant not in df.columns:
            return df.copy()
        s = df[pollutant]
        mask = pd.Series([True] * len(df), index=df.index)
        if min_value is not None:
            mask &= s >= min_value
        if max_value is not None:
            mask &= s <= max_value
        return df[mask].copy()

    @staticmethod
    def calculate_statistics(df: pd.DataFrame, by: str = "sensor_id") -> pd.DataFrame:
        """Calculate mean, median, min, max, std per pollutant grouped by `by` (default sensor_id).
        Returns DataFrame with one row per group and columns for each pollutant-stat pair.
        """
        pollutant_cols = [c for c in ["pm25", "pm10", "no2", "o3"] if c in df.columns]
        if not pollutant_cols:
            return pd.DataFrame()
        return df.groupby(by)[pollutant_cols].agg(["mean", "median", "min", "max", "std"])

    @staticmethod
    def categorize_by_thresholds(df: pd.DataFrame, thresholds: dict) -> pd.DataFrame:
        """Add classification columns per pollutant based on thresholds.

        thresholds should be a dict with keys like 'pm25_safe', 'pm25_moderate', 'pm25_danger',
        'pm10_safe', etc. The function will add columns `pm25_cat`, `pm10_cat` etc., where category
        is one of 'Safe','Moderate','Unhealthy','Dangerous', or 'Unknown'.
        """
        df = df.copy()
        def classify_val(val, safe, moderate, danger):
            try:
                v = float(val)
            except Exception:
                return "Unknown"
            if v <= safe:
                return "Safe"
            if v <= moderate:
                return "Moderate"
            if v <= danger:
                return "Unhealthy"
            return "Dangerous"

        for pollutant in ["pm25", "pm10"]:
            if pollutant in df.columns:
                s = f"{pollutant}_cat"
                safe = thresholds.get(f"{pollutant}_safe")
                moderate = thresholds.get(f"{pollutant}_moderate")
                danger = thresholds.get(f"{pollutant}_danger")
                if safe is None or moderate is None or danger is None:
                    df[s] = "Unknown"
                    continue
                df[s] = df[pollutant].apply(classify_val, args=(safe, moderate, danger))
        return df
