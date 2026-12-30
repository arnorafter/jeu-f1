import csv
import unittest
from pathlib import Path

from f1_driver_ai_v51 import DriverProfileV51
from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91, PitPlanV91
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_safety_car_orchestration_v98 import SafetyCarPlanV98
from f1_safety_car_season_v103 import (
    GrandPrixPlanV103, run_safety_car_season_v103,
    simulate_classified_safety_car_race_v103,
)

ROOT = Path(__file__).resolve().parents[1]
ROSTER = ROOT / "V91" / "V53_official_driver_roster.csv"


def official_cars():
    with ROSTER.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    return tuple(
        RaceCarV91(
            f"CAR-{i:02d}", DriverProfileV51.from_mapping(row),
            91.0 + (i % 6) * 0.04, 110.0, "Medium",
            crew_skill=70, pace_variation_s=0.0,
        )
        for i, row in enumerate(rows, 1)
    )


def gp_plan(name, cars, safety_car=False):
    laps = 5 if safety_car else 4
    cfg = RaceConfigV91(
        race_laps=laps,
        circuit=CircuitProfile(f"{name} synthetic V103", 5.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
        pit_lane_loss_s=18.0,
        safety_car_laps=(2, 3, 4) if safety_car else (),
        pit_plans=tuple(PitPlanV91(2, c.car_id, "Soft") for c in cars),
        seed=20261220,
    )
    plan = SafetyCarPlanV98(2, 3, True, 4, 5) if safety_car else None
    return GrandPrixPlanV103(name, cars, cfg, plan)


class V103SafetyCarSeasonTests(unittest.TestCase):
    def test_historical_reference_is_carried_without_changing_race_result(self):
        from dataclasses import replace
        cars = official_cars()
        plan = gp_plan("Abu Dhabi", cars, False)
        reference = {"gp": "Abu Dhabi", "median_lap_s": 92.5, "status": "historical_reference_available"}
        with_reference = replace(plan, historical_reference=reference)
        result = run_safety_car_season_v103((with_reference,))
        self.assertEqual(result.historical_references, (reference,))
        self.assertEqual(result.championship.completed_grands_prix, 1)

    def test_safety_car_race_flows_through_v95_points(self):
        cars = official_cars()
        result = simulate_classified_safety_car_race_v103(
            cars, gp_plan("Abu Dhabi", cars, True).config,
            "Abu Dhabi", SafetyCarPlanV98(2, 3, True, 4, 5),
        )
        self.assertEqual(len(result.classified.classification), 18)
        self.assertEqual(tuple(x.points for x in result.classified.classification[:6]),
                         (10.0, 6.0, 4.0, 3.0, 2.0, 1.0))
        self.assertEqual([x.lap for x in result.transitions], [2, 3, 4, 5])
        self.assertTrue(all(x.safety_car for x in result.classified.race.result.physics_ledger
                            if x.lap in (2, 3, 4)))

    def test_two_rounds_aggregate_driver_and_constructor_titles(self):
        cars = official_cars()
        out = run_safety_car_season_v103((
            gp_plan("Abu Dhabi", cars, True),
            gp_plan("Monza", cars, False),
        ))
        self.assertEqual(out.championship.completed_grands_prix, 2)
        self.assertEqual(out.championship.grand_prix, ("Abu Dhabi", "Monza"))
        self.assertEqual(len(out.classified_races), 2)
        self.assertEqual(len(out.championship.drivers), 18)
        self.assertEqual(len(out.championship.teams), 6)
        self.assertEqual(len(out.safety_car_transitions[0]), 4)
        self.assertEqual(out.safety_car_transitions[1], ())
        self.assertEqual(
            sum(x.points for x in out.championship.drivers),
            sum(x.points for x in out.championship.teams),
        )

    def test_plan_adjuster_receives_only_completed_prior_race_classifications(self):
        from dataclasses import replace
        cars = official_cars()
        rounds = (gp_plan("Abu Dhabi", cars), gp_plan("Monza", cars))
        observations = []

        def adjust(plan, completed):
            observations.append((plan.gp, len(completed), tuple(
                len(race.classification) for race in completed
            )))
            if completed:
                changed = tuple(replace(stop, lap=3) for stop in plan.config.pit_plans)
                return replace(plan, config=replace(plan.config, pit_plans=changed))
            return plan

        result = run_safety_car_season_v103(rounds, plan_adjuster=adjust)
        self.assertEqual(observations, [
            ("Abu Dhabi", 0, ()),
            ("Monza", 1, (18,)),
        ])
        self.assertEqual(result.championship.completed_grands_prix, 2)

    def test_plan_adjuster_cannot_change_physics_or_roster(self):
        from dataclasses import replace
        cars = official_cars()
        rounds = (gp_plan("Abu Dhabi", cars),)

        def invalid_adjustment(plan, completed):
            return replace(plan, config=replace(plan.config, pit_lane_loss_s=plan.config.pit_lane_loss_s + 1))

        with self.assertRaisesRegex(ValueError, "only starting slicks and pit plans"):
            run_safety_car_season_v103(rounds, plan_adjuster=invalid_adjustment)

    def test_rejects_duplicate_round_and_roster_change(self):
        cars = official_cars()
        with self.assertRaisesRegex(ValueError, "duplicate Grand Prix"):
            run_safety_car_season_v103((
                gp_plan("Monza", cars), gp_plan("Monza", cars)
            ))
        changed = list(cars)
        from dataclasses import replace
        changed[-1] = replace(changed[-1], profile=replace(changed[-1].profile, team="Ferrari"))
        with self.assertRaisesRegex(ValueError, "roster differs"):
            run_safety_car_season_v103((
                gp_plan("Abu Dhabi", cars), gp_plan("Monza", tuple(changed))
            ))

    def test_starting_grid_order_controls_only_opening_lap_tie_order(self):
        cars = official_cars()
        grid = tuple(car.car_id for car in reversed(cars))
        result = simulate_classified_safety_car_race_v103(
            cars, gp_plan("Abu Dhabi", cars).config, "Abu Dhabi", None,
            starting_grid_order=grid,
        )
        opening = {
            row.car_id: row.position_before_lap
            for row in result.classified.race.result.decisions
            if row.lap == 1
        }
        self.assertEqual(
            tuple(car_id for car_id, _ in sorted(opening.items(), key=lambda item: item[1])),
            grid,
        )

    def test_rejects_incomplete_or_duplicate_starting_grid_before_race(self):
        cars = official_cars()
        for grid in (
            tuple(car.car_id for car in cars[:-1]),
            tuple(car.car_id for car in cars[:-1]) + (cars[0].car_id,),
        ):
            with self.subTest(grid=grid), self.assertRaisesRegex(ValueError, "starting grid"):
                simulate_classified_safety_car_race_v103(
                    cars, gp_plan("Abu Dhabi", cars).config, "Abu Dhabi", None,
                    starting_grid_order=grid,
                )

    def test_rejects_plan_calendar_mismatch_before_race(self):
        cars = official_cars()
        bad = gp_plan("Abu Dhabi", cars, True)
        cfg = RaceConfigV91(
            race_laps=5, circuit=bad.config.circuit,
            weather=bad.config.weather, pit_lane_loss_s=18.0,
            safety_car_laps=(2, 3), pit_plans=bad.config.pit_plans,
            seed=bad.config.seed,
        )
        with self.assertRaisesRegex(ValueError, "must match the explicit"):
            simulate_classified_safety_car_race_v103(
                cars, cfg, "Abu Dhabi", SafetyCarPlanV98(2, 3, True, 4, 5)
            )


    def test_runs_all_18_validated_gps_end_to_end_with_live_safety_car(self):
        from f1_vehicle_potential_v92 import GP_NAMES

        cars = official_cars()
        rounds = []
        for index, gp in enumerate(GP_NAMES):
            if index == 0:
                rounds.append(gp_plan(gp, cars, True))
            else:
                rounds.append(gp_plan(gp, cars, False))

        out = run_safety_car_season_v103(tuple(rounds))
        self.assertEqual(out.championship.completed_grands_prix, 18)
        self.assertEqual(out.championship.grand_prix, GP_NAMES)
        self.assertEqual(len(out.classified_races), 18)
        self.assertTrue(all(len(r.classification) == 18 for r in out.classified_races))
        self.assertEqual(len(out.championship.drivers), 18)
        self.assertEqual(len(out.championship.teams), 6)
        self.assertTrue(all(x.race_starts == 18 for x in out.championship.drivers))
        self.assertTrue(all(x.race_starts == 54 for x in out.championship.teams))
        self.assertEqual(len(out.safety_car_transitions[0]), 4)
        self.assertTrue(all(not transitions for transitions in out.safety_car_transitions[1:]))
        self.assertEqual(
            sum(len(r.race.result.physics_ledger) for r in out.classified_races),
            (17 * 4 + 5) * 18,
        )
        self.assertEqual(
            sum(x.points for x in out.championship.drivers),
            sum(x.points for x in out.championship.teams),
        )


if __name__ == "__main__":
    unittest.main()
