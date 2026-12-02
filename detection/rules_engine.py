"""Hard business rules for safety-critical thresholds."""
from dataclasses import dataclass

@dataclass
class RuleResult:
    triggered: bool
    rule_name: str
    severity: str
    message: str

class RulesEngine:
    MAX_ALTITUDE_M = 13000
    MIN_ALTITUDE_M = -100
    MAX_SPEED_KMH = 1200
    MAX_TEMP_C = 900
    MAX_VERTICAL_SPEED_MS = 30

    def evaluate(self, frame):
        results = []
        if frame["altitude_m"] > self.MAX_ALTITUDE_M:
            results.append(RuleResult(True, "altitude_exceeded", "critical",
                "Altitude " + str(frame["altitude_m"]) + "m exceeds envelope"))
        if frame["altitude_m"] < self.MIN_ALTITUDE_M:
            results.append(RuleResult(True, "altitude_below_ground", "critical",
                "Altitude below ground"))
        if frame["speed_kmh"] > self.MAX_SPEED_KMH:
            results.append(RuleResult(True, "overspeed", "critical",
                "Overspeed " + str(frame["speed_kmh"]) + " km/h"))
        if frame["temperature_c"] > self.MAX_TEMP_C:
            results.append(RuleResult(True, "engine_overheat", "critical",
                "Engine overheat " + str(frame["temperature_c"]) + " C"))
        if abs(frame["vertical_speed_ms"]) > self.MAX_VERTICAL_SPEED_MS:
            results.append(RuleResult(True, "extreme_vspeed", "warning",
                "Vertical speed exceeds envelope"))
        return results
