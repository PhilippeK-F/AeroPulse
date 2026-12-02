"""Generate nominal training data and fit the Isolation Forest."""
import pickle
import numpy as np
from producer.flight_simulator import FlightSimulator
from producer.config import ProducerConfig
from detection.ml_detector import MLAnomalyDetector

def generate_nominal(n_frames=20000):
    sim = FlightSimulator(ProducerConfig(num_flights=50, msg_rate_hz=10, seed=7))
    rows = []
    for _ in range(n_frames // 50):
        for flight in sim.flights:
            f = sim._generate_frame(flight)
            rows.append([f.altitude_m, f.speed_kmh, f.temperature_c, f.pressure_hpa, f.vertical_speed_ms])
            flight["t_phase"] += 0.1
            if flight["t_phase"] >= sim.PHASE_DURATION:
                flight["t_phase"] = 0.0
                flight["phase_idx"] = (flight["phase_idx"] + 1) % 6
    return np.array(rows)

def main():
    data = generate_nominal()
    det = MLAnomalyDetector()
    det.train(data, contamination=0.01)
    with open("detection/models/isolation_forest_v1.pkl", "wb") as f:
        pickle.dump(det.model, f)
    print("Model trained on", data.shape[0], "samples")

if __name__ == "__main__":
    main()
