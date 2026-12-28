import csv
import unittest
from pathlib import Path

from f1_driver_ai_v51 import DriverProfileV51
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_integrated_race_engine_v91 import PitPlanV91, RaceCarV91, RaceConfigV91
from V292.procedural_race_weather_v292 import generate_race_weather_v292
from V299.live_rain_bridge_v299 import (
    LiveRainBridgeErrorV299, simulate_live_race_with_rain_schedule_v299,
    simulate_procedural_live_race_v299,
)

ROOT = Path(__file__).resolve().parents[1]
ROSTER = ROOT / "V91" / "V53_official_driver_roster.csv"


def official_cars():
    with ROSTER.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    return [
        RaceCarV91(
            car_id=f"CAR-{i:02d}", profile=DriverProfileV51.from_mapping(row),
            base_lap_time_s=91.0 + (i % 6) * 0.04, initial_fuel_kg=110.0,
            starting_compound="Medium", crew_skill=70, pace_variation_s=0.0,
        )
        for i, row in enumerate(rows, 1)
    ]


def dry_config(cars, **overrides):
    values = dict(
        race_laps=4,
        circuit=CircuitProfile("V299 controlled live rain test", 5.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0, rain_intensity=0.0),
        pit_lane_loss_s=18.0,
        pit_plans=tuple(PitPlanV91(2, car.car_id, "Soft") for car in cars),
        seed=20261219,
    )
    values.update(overrides)
    return RaceConfigV91(**values)


class LiveRainBridgeV299Tests(unittest.TestCase):
    def test_v101_runs_the_v294_rain_subclass_for_all_18_cars(self):
        cars = official_cars()
        result = simulate_live_race_with_rain_schedule_v299(
            cars, dry_config(cars), {2: 0.5, 3: 0.8}
        )
        self.assertEqual(len(result.final_standings), 18)
        self.assertEqual(len(result.physics_ledger), 72)
        wet = [row for row in result.physics_ledger if row.lap in (2, 3)]
        dry = [row for row in result.physics_ledger if row.lap in (1, 4)]
        self.assertEqual(len(wet), 36)
        self.assertEqual(len(dry), 36)
        self.assertTrue(all(any("Slick-only model" in warning for warning in row.warnings) for row in wet))
        self.assertTrue(all(not any("Slick-only model" in warning for warning in row.warnings) for row in dry))
        self.assertTrue(all(event.compound_fitted == "Soft" for event in result.pit_events))

    def test_v292_timeline_flows_through_v294_schedule_into_v101(self):
        cars = official_cars()
        timeline = generate_race_weather_v292("Abu Dhabi", 4, 2942026, rain_override=True)
        result = simulate_procedural_live_race_v299(
            cars, dry_config(cars), timeline, rain_intensity=0.6
        )
        rain_laps = {row["lap"] for row in timeline["timeline"] if row["rainfall"] == "RAIN"}
        self.assertTrue(rain_laps)
        self.assertEqual(len(result.final_standings), 18)
        self.assertEqual(len(result.physics_ledger), 72)
        wet = [row for row in result.physics_ledger if row.lap in rain_laps]
        self.assertEqual(len(wet), 18 * len(rain_laps))
        self.assertTrue(all(any("Slick-only model" in warning for warning in row.warnings) for row in wet))

    def test_live_lap_control_remains_available_with_rain_bridge(self):
        cars = official_cars()
        observed_laps = []
        def control(lap, standings, ledger, pits):
            observed_laps.append(lap)
            return {}
        result = simulate_live_race_with_rain_schedule_v299(
            cars, dry_config(cars), {2: 0.4}, lap_control_source=control
        )
        self.assertEqual(observed_laps, [1, 2, 3, 4])
        self.assertEqual(len(result.final_standings), 18)

    def test_rejects_ambiguous_or_mismatched_weather_inputs(self):
        cars = official_cars()
        base = dry_config(cars, rain_by_lap={2: 0.2})
        with self.assertRaisesRegex(LiveRainBridgeErrorV299, "already has a rain schedule"):
            simulate_live_race_with_rain_schedule_v299(cars, base, {3: 0.5})
        with self.assertRaisesRegex(LiveRainBridgeErrorV299, "distance"):
            simulate_procedural_live_race_v299(
                cars, dry_config(cars),
                generate_race_weather_v292("Abu Dhabi", 3, 2942026, rain_override=True),
                rain_intensity=0.5,
            )
        with self.assertRaisesRegex(ValueError, "rain_intensity"):
            simulate_procedural_live_race_v299(
                cars, dry_config(cars),
                generate_race_weather_v292("Abu Dhabi", 4, 2942026, rain_override=True),
                rain_intensity=1.1,
            )


if __name__ == "__main__":
    unittest.main()
