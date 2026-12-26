import csv
import unittest
from pathlib import Path
from f1_driver_ai_v51 import DriverProfileV51
from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91, PitPlanV91
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_event_driven_race_engine_v101 import simulate_event_driven_race_v101
from V259.race_observation_bridge_v259 import build_engineer_observation_v259, build_player_race_interaction_v259, build_race_signals_v259

ROOT = Path(__file__).resolve().parents[1]
ROSTER = ROOT / "V91" / "V53_official_driver_roster.csv"

def race_result():
    with ROSTER.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    cars = tuple(RaceCarV91(f"CAR-{index:02d}", DriverProfileV51.from_mapping(row),
        91.0 + (index % 6) * 0.04, 110.0, "Medium", crew_skill=70, pace_variation_s=0.0)
        for index, row in enumerate(rows, 1))
    config = RaceConfigV91(race_laps=4, circuit=CircuitProfile("V259 bridge test", 5.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0), pit_lane_loss_s=18.0,
        safety_car_laps=(2,), pit_plans=(PitPlanV91(2, "CAR-02", "Soft"),),
        require_two_slick_compounds=False, seed=20261226)
    return simulate_event_driven_race_v101(cars, config)

class RaceObservationBridgeV259Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = race_result()
    def test_engineer_observation_uses_real_standings_and_temperature(self):
        state = build_engineer_observation_v259(self.result, 1, "CAR-01")
        self.assertEqual(len(state["rivals"]), 17)
        self.assertIn("player", state["tyre_temperatures_c"])
        self.assertNotIn("future_weather", state)
    def test_weather_only_appears_when_explicitly_observed(self):
        state = build_engineer_observation_v259(self.result, 1, "CAR-01",
            observed_weather={"weather_now": "dry", "forecast": "sunny tomorrow"})
        self.assertEqual(state["weather_now"], "dry")
        self.assertNotIn("forecast", state)
    def test_safety_car_flash_comes_from_physics_ledger_transition(self):
        signals = build_race_signals_v259(self.result, 2)
        sc = [signal for signal in signals if signal.kind == "SAFETY_CAR"]
        self.assertEqual(len(sc), 1)
        self.assertEqual(sc[0].facts["status"], "deployed")
    def test_pit_flash_comes_from_recorded_pit_event(self):
        signals = build_race_signals_v259(self.result, 2)
        pit = [signal for signal in signals if signal.kind == "RIVAL_PIT_STOP"]
        self.assertEqual(len(pit), 1)
        self.assertEqual(pit[0].facts["driver"], self.result.pit_events[0].driver)
    def test_weather_change_requires_explicit_observation(self):
        signals = build_race_signals_v259(self.result, 3,
            observed_weather_change={"message": "La pluie commence", "rain_observed": True})
        weather = [signal for signal in signals if signal.kind == "WEATHER_CHANGE"]
        self.assertEqual(len(weather), 1)
        self.assertTrue(weather[0].facts["rain_observed"])
    def test_interaction_snapshot_is_player_safe(self):
        snapshot = build_player_race_interaction_v259(self.result, 2, "CAR-01")
        self.assertEqual(snapshot["lap"], 2)
        self.assertEqual(len(snapshot["engineer_topics"]["RIVALS"]["facts"]["rivals"]), 17)
        self.assertFalse(snapshot["future_information_used"])
        self.assertFalse(snapshot["hidden_optima_accessed"])
        self.assertFalse(snapshot["wet_race_enabled"])
        self.assertEqual(snapshot["next_flash"]["kind"], "SAFETY_CAR")
    def test_invalid_lap_and_missing_player_are_rejected(self):
        with self.assertRaises(ValueError):
            build_engineer_observation_v259(self.result, 0, "CAR-01")
        with self.assertRaises(ValueError):
            build_engineer_observation_v259(self.result, 1, "UNKNOWN")

if __name__ == "__main__":
    unittest.main(verbosity=2)
