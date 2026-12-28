import csv
import unittest
from pathlib import Path

from f1_driver_ai_v51 import DriverProfileV51
from f1_race_physics_v40 import (
    CircuitProfile, LapConditions, PhysicsConfig, TyreState, Weather, simulate_lap,
)
from f1_integrated_race_engine_v91 import (
    PitPlanV91, RaceCarV91, RaceConfigV91, simulate_integrated_race_v91,
)
from V292.procedural_race_weather_v292 import generate_race_weather_v292
from V294.rain_enabled_race_v294 import (
    RainEnabledRaceConfigV294,
    RainRaceConfigErrorV294,
    simulate_rain_enabled_race_v294,
    rain_schedule_from_timeline_v294,
    simulate_procedural_weather_race_v294,
)

ROOT = Path(__file__).resolve().parents[1]
ROSTER = ROOT / "V91" / "V53_official_driver_roster.csv"


def official_cars():
    with ROSTER.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    cars = []
    for i, row in enumerate(rows, 1):
        cars.append(RaceCarV91(
            car_id=f"CAR-{i:02d}",
            profile=DriverProfileV51.from_mapping(row),
            base_lap_time_s=91.0 + (i % 6) * 0.04,
            initial_fuel_kg=110.0,
            starting_compound="Medium",
            crew_skill=70,
            pace_variation_s=0.0,
        ))
    return cars


def config(cars, **overrides):
    values = dict(
        race_laps=4,
        circuit=CircuitProfile("V294 controlled rain test", 5.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0, rain_intensity=0.0),
        pit_lane_loss_s=18.0,
        pit_plans=tuple(PitPlanV91(2, car.car_id, "Soft") for car in cars),
        seed=20261219,
    )
    values.update(overrides)
    return RainEnabledRaceConfigV294(**values)


class RainEnabledRaceV294Tests(unittest.TestCase):
    def test_existing_v40_slick_rain_coefficients_are_applied_exactly(self):
        circuit = CircuitProfile("V294 isolated physics", 5.0)
        weather = Weather(air_temp_c=22.0, track_temp_c=30.0, rain_intensity=0.0)
        config_v40 = PhysicsConfig()
        dry_tyre = TyreState("Medium")
        wet_tyre = TyreState("Medium")
        dry = simulate_lap(
            lap=1, circuit=circuit, weather=weather, compound="Medium",
            tyre=dry_tyre, fuel_before_kg=100.0, driver_tire_score=74,
            conditions=LapConditions(rain_intensity=0.0), config=config_v40,
        )
        wet = simulate_lap(
            lap=1, circuit=circuit, weather=weather, compound="Medium",
            tyre=wet_tyre, fuel_before_kg=100.0, driver_tire_score=74,
            conditions=LapConditions(rain_intensity=0.5), config=config_v40,
        )
        self.assertAlmostEqual(
            wet.wet_slick_loss_s,
            config_v40.slick_wet_grip_penalty_s_at_full_rain * 0.5,
            places=9,
        )
        self.assertLess(wet.wear_increment, dry.wear_increment)
        self.assertLess(wet.tyre_temp_after_c, dry.tyre_temp_after_c)
        self.assertLess(wet.fuel_burn_kg, dry.fuel_burn_kg)

    def test_full_18_car_race_accepts_rain_and_records_slick_only_warning(self):
        cars = official_cars()
        result = simulate_rain_enabled_race_v294(
            cars, config(cars, rain_by_lap={2: 0.5, 3: 0.8})
        )
        self.assertEqual(len(result.final_standings), 18)
        self.assertEqual(len(result.physics_ledger), 18 * 4)
        wet_rows = [row for row in result.physics_ledger if row.lap in (2, 3)]
        dry_rows = [row for row in result.physics_ledger if row.lap in (1, 4)]
        self.assertEqual(len(wet_rows), 36)
        self.assertEqual(len(dry_rows), 36)
        self.assertTrue(all(any("Slick-only model" in w for w in row.warnings) for row in wet_rows))
        self.assertTrue(all(not any("Slick-only model" in w for w in row.warnings) for row in dry_rows))
        self.assertEqual(len(result.pit_events), 18)
        self.assertTrue(all(event.compound_fitted == "Soft" for event in result.pit_events))

    def test_rain_race_is_deterministic(self):
        cars = official_cars()
        cfg = config(cars, rain_by_lap={2: 0.35, 3: 0.75})
        a = simulate_rain_enabled_race_v294(cars, cfg)
        b = simulate_rain_enabled_race_v294(cars, cfg)
        self.assertEqual(a.final_standings, b.final_standings)
        self.assertEqual(a.physics_ledger, b.physics_ledger)
        self.assertEqual(a.pit_events, b.pit_events)

    def test_v292_rain_window_maps_to_explicit_v40_intensity(self):
        timeline = generate_race_weather_v292(
            "Abu Dhabi", 4, 2942026, rain_override=True
        )
        schedule = rain_schedule_from_timeline_v294(timeline, 0.5)
        expected = {
            row["lap"]: 0.5 for row in timeline["timeline"]
            if row["rainfall"] == "RAIN"
        }
        self.assertEqual(schedule, expected)
        self.assertGreater(len(schedule), 0)

    def test_v292_generated_rain_runs_through_full_18_car_physics(self):
        cars = official_cars()
        timeline = generate_race_weather_v292(
            "Abu Dhabi", 4, 2942026, rain_override=True
        )
        result = simulate_procedural_weather_race_v294(
            cars, config(cars), timeline, rain_intensity=0.6
        )
        wet_laps = {
            row["lap"] for row in timeline["timeline"]
            if row["rainfall"] == "RAIN"
        }
        self.assertEqual(len(result.final_standings), 18)
        self.assertEqual(len(result.physics_ledger), 72)
        wet_rows = [row for row in result.physics_ledger if row.lap in wet_laps]
        self.assertEqual(len(wet_rows), 18 * len(wet_laps))
        self.assertTrue(all(any("Slick-only model" in warning for warning in row.warnings)
                            for row in wet_rows))

    def test_timeline_rejects_mismatched_distance_and_unapproved_intensity(self):
        timeline = generate_race_weather_v292(
            "Abu Dhabi", 4, 2942026, rain_override=True
        )
        with self.assertRaisesRegex(RainRaceConfigErrorV294, "intensity"):
            rain_schedule_from_timeline_v294(timeline, 1.1)
        with self.assertRaisesRegex(RainRaceConfigErrorV294, "intensity"):
            rain_schedule_from_timeline_v294(timeline, 10 ** 10000)
        with self.assertRaisesRegex(RainRaceConfigErrorV294, "contiguous"):
            rain_schedule_from_timeline_v294(
                [{"lap": 2, "rainfall": "RAIN"}], 0.5
            )
        cars = official_cars()
        with self.assertRaisesRegex(RainRaceConfigErrorV294, "length"):
            simulate_procedural_weather_race_v294(
                cars, config(cars), generate_race_weather_v292(
                    "Abu Dhabi", 3, 2942026, rain_override=True
                ), rain_intensity=0.5
            )

    def test_original_v91_dry_gate_remains_unchanged(self):
        cars = official_cars()
        original = RaceConfigV91(
            race_laps=4,
            circuit=CircuitProfile("V294 dry gate regression", 5.0),
            pit_plans=tuple(PitPlanV91(2, car.car_id, "Soft") for car in cars),
            rain_by_lap={3: 0.5},
        )
        with self.assertRaisesRegex(ValueError, "intermediate/wet tyre physics is not integrated"):
            simulate_integrated_race_v91(cars, original)

    def test_rejects_static_rain_and_invalid_schedules(self):
        cars = official_cars()
        with self.assertRaisesRegex(RainRaceConfigErrorV294, "static Weather"):
            simulate_rain_enabled_race_v294(
                cars, config(cars, weather=Weather(rain_intensity=0.1))
            )
        for schedule in (
            {0: 0.2}, {5: 0.2}, {2: -0.1}, {2: 1.1}, {2: True},
            {2: float("nan")}, {2: 10 ** 10000},
        ):
            with self.subTest(schedule_keys=list(schedule)):
                with self.assertRaises(RainRaceConfigErrorV294):
                    simulate_rain_enabled_race_v294(
                        cars, config(cars, rain_by_lap=schedule)
                    )

    def test_formation_lap_rejects_rain_schedule(self):
        cars = official_cars()
        with self.assertRaisesRegex(RainRaceConfigErrorV294, "Formation lap"):
            simulate_rain_enabled_race_v294(
                cars, config(
                    cars, race_laps=4, formation_lap=True, start_lap=1, end_lap=1,
                    require_two_slick_compounds=False, pit_plans=(),
                    rain_by_lap={1: 0.5},
                )
            )


if __name__ == "__main__":
    unittest.main()
