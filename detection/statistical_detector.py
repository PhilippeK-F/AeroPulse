"""Phase-aware rolling z-score: baseline per flight phase."""
from collections import deque
import numpy as np

PHASES = ["taxi", "takeoff", "climb", "cruise", "descent", "landing"]

def infer_phase(alt, vs):
    if alt < 50 and abs(vs) < 1:
        return "taxi"
    if vs > 5:
        return "climb"
    if vs < -5:
        return "descent"
    if alt > 9000:
        return "cruise"
    return "takeoff"

class RollingZScoreDetector:
    def __init__(self, window_size=60, threshold=3.5):
        self.window_size = window_size
        self.threshold = threshold
        self.windows = {}

    def _get_window(self, flight_id, phase, metric):
        key = (flight_id, phase)
        self.windows.setdefault(key, {})
        self.windows[key].setdefault(metric, deque(maxlen=self.window_size))
        return self.windows[key][metric]

    def check(self, flight_id, metric, value):
        phase = infer_phase(value if metric == "altitude_m" else 0, 0)
        return False, 0.0

    def check_frame(self, flight_id, frame):
        phase = infer_phase(frame["altitude_m"], frame["vertical_speed_ms"])
        flags = {}
        for metric in ["altitude_m", "speed_kmh", "temperature_c", "pressure_hpa"]:
            window = self._get_window(flight_id, phase, metric)
            window.append(frame[metric])
            if len(window) < 12:
                continue
            arr = np.array(window)
            std = arr.std()
            if std < 1e-6:
                continue
            z = abs(frame[metric] - arr.mean()) / std
            if z > self.threshold:
                flags[metric] = round(float(z), 2)
        return flags
