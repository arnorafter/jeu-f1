import csv
import unittest
from pathlib import Path

from f1_driver_ai_v51 import DriverProfileV51
from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91, PitPlanV91
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_season_runner_v97 import GrandPrixPlanV97, run_season_v97


ROOT = Path(__file__).resolve().parents[1]
ROSTER = ROOT / "V91" / "V53_official_driver_roster.csv"


def official_cars():
    with ROSTER.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    cars = []
    for index, row in enumerate(rows, 1):
        cars.append(RaceCarV91(
            f"CAR-{index:02d}", DriverProfileV51.from_mapping(row),
            91.0 + (index % 6) * 0.04, 110.0, "Medium",
            crew_skill=70, pace_variation_s=0.0,
        ))
    return tuple(cars)


def plan(gp, cars):
    config = RaceConfigV91(
        race_laps=3,
        circuit=CircuitProfile(f"{gp} synthetic test", 5.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
        pit_lane_loss_s=18.0,
        pit_plans=tuple(PitPlanV91(2, car.car_id, "Soft") for car in cars),
        seed=20261219,
    )
    return GrandPrixPlanV97(gp, cars, config)


class V97SeasonRunnerTests(unittest.TestCase):
    def test_runs_two_complete_grands_prix_and_builds_both_titles(self):
        cars = official_cars()
        result = run_season_v97((plan("Abu Dhabi", cars), plan("Monza", cars)))
        self.assertEqual(len(result.classified_races), 2)
        self.assertEqual(result.championship.completed_grands_prix, 2)
        self.assertEqual(result.championship.grand_prix, ("Abu Dhabi", "Monza"))
        self.assertEqual(len(result.championship.drivers), 18)
        self.assertEqual(len(result.championship.teams), 6)
        self.assertTrue(all(entry.race_starts == 2 for entry in result.championship.drivers))
        self.assertTrue(all(entry.race_starts == 6 for entry in result.championship.teams))
        self.assertEqual(
            sum(entry.points for entry in result.championship.drivers),
            sum(entry.points for entry in result.championship.teams),
        )

    def test_rejects_duplicate_round_before_running_a_race(self):
        cars = official_cars()
        with self.assertRaisesRegex(ValueError, "duplicate Grand Prix"):
            run_season_v97((plan("Monza", cars), plan("Monza", cars)))

    def test_rejects_roster_change_before_running_a_race(self):
        cars = official_cars()
        changed = list(cars)
        changed[-1] = RaceCarV91(
            changed[-1].car_id, changed[-1].profile, changed[-1].base_lap_time_s,
            changed[-1].initial_fuel_kg, changed[-1].starting_compound,
            crew_skill=changed[-1].crew_skill,
        )
        original_profile = changed[-1].profile
        from dataclasses import replace
        changed[-1] = replace(changed[-1], profile=replace(original_profile, team="Ferrari"))
        with self.assertRaisesRegex(ValueError, "roster differs"):
            run_season_v97((plan("Abu Dhabi", cars), plan("Monza", tuple(changed))))

    def test_rejects_incomplete_grid(self):
        cars = official_cars()
        with self.assertRaisesRegex(ValueError, "exactly 18"):
            run_season_v97((plan("Abu Dhabi", cars[:17]),))


    def test_runs_the_complete_frozen_18_round_calendar_end_to_end(self):
        from f1_vehicle_potential_v92 import GP_NAMES

        cars = official_cars()
        rounds = tuple(plan(gp, cars) for gp in GP_NAMES)
        result = run_season_v97(rounds)

        self.assertEqual(len(GP_NAMES), 18)
        self.assertEqual(result.championship.completed_grands_prix, 18)
        self.assertEqual(result.championship.grand_prix, GP_NAMES)
        self.assertEqual(len(result.classified_races), 18)
        self.assertTrue(all(len(race.classification) == 18 for race in result.classified_races))
        self.assertEqual(len(result.championship.drivers), 18)
        self.assertEqual(len(result.championship.teams), 6)
        self.assertTrue(all(entry.race_starts == 18 for entry in result.championship.drivers))
        self.assertTrue(all(entry.race_starts == 54 for entry in result.championship.teams))
        self.assertEqual(
            sum(entry.points for entry in result.championship.drivers),
            sum(entry.points for entry in result.championship.teams),
        )
        self.assertEqual(
            sum(len(race.race.result.physics_ledger) for race in result.classified_races),
            18 * 3 * 18,
        )


if __name__ == "__main__":
    unittest.main()
