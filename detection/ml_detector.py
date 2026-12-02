"""Isolation Forest anomaly detector."""
import pickle
from pathlib import Path
import numpy as np
from sklearn.ensemble import IsolationForest

class MLAnomalyDetector:
    METRICS = ["altitude_m", "speed_kmh", "temperature_c", "pressure_hpa", "vertical_speed_ms"]

    def __init__(self, model_path=None):
        self.model = None
        if model_path and Path(model_path).exists():
            with open(model_path, "rb") as f:
                self.model = pickle.load(f)

    def train(self, data, contamination=0.05):
        self.model = IsolationForest(n_estimators=100, contamination=contamination, random_state=42)
        self.model.fit(data)

    def predict(self, frame):
        if self.model is None:
            return False, 0.0
        features = np.array([[frame[m] for m in self.METRICS]])
        score = self.model.score_samples(features)[0]
        is_anomaly = self.model.predict(features)[0] == -1
        return bool(is_anomaly), round(float(score), 4)
