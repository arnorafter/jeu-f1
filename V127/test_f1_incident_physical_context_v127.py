import csv
import unittest
from dataclasses import replace
from pathlib import Path

from f1_driver_ai_v51 import DriverProfileV51
from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91, PitPlanV91
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_incident_physical_context_v127 import (
    IncidentObservationV127,
    SafetyCarDecisionV127,
    run_incident_driven_race_v127,
)

ROOT = Path(__file__).resolve().parents[1]
ROSTER = ROOT / "V91" / "V53_official_driver_roster.csv"


def grid():
    with ROSTER.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    return tuple(
        RaceCarV91(
            f"CAR-{index:02d}", DriverProfileV51.from_mapping(row),
            91.0 + (index % 6) * 0.04, 110.0, "Medium",
            crew_skill=70, pace_variation_s=0.0,
        )
        for index, row in enumerate(rows, 1)
    )


def config(cars):
    return RaceConfigV91(
        race_laps=5,
        circuit=CircuitProfile("V127 context test circuit", 5.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
        pit_lane_loss_s=18.0,
        safety_car_laps=(),
        pit_plans=tuple(PitPlanV91(2, car.car_id, "Soft") for car in cars),
        seed=20261220,
    )


def replace_car_id(car, car_id):
    return replace(car, car_id=car_id)


class V127IncidentPhysicalContextTests(unittest.TestCase):
    def test_rejects_duplicate_race_car_ids_before_simulation(self):
        cars = grid()
        duplicated = (cars[0],) + cars[1:-1] + (replace_car_id(cars[-1], cars[0].car_id),)
        with self.assertRaisesRegex(ValueError, "race car IDs must be unique"):
            run_incident_driven_race_v127(
                duplicated, config(duplicated),
                incident_source=lambda context: (),
                safety_car_policy=lambda context: SafetyCarDecisionV127(
                    False, "explicit-no-deployment"
                ),
            )

    def test_rejects_blank_race_car_id_before_simulation(self):
        cars = grid()
        invalid = (replace_car_id(cars[0], " "),) + cars[1:]
        with self.assertRaisesRegex(ValueError, "non-empty strings"):
            run_incident_driven_race_v127(
                invalid, config(invalid),
                incident_source=lambda context: (),
                safety_car_policy=lambda context: SafetyCarDecisionV127(
                    False, "explicit-no-deployment"
                ),
            )

    def test_incident_source_receives_complete_previous_lap_physical_context(self):
        cars = grid()
        cfg = config(cars)
        source_contexts = []
        policy_contexts = []

        def incident_source(context):
            source_contexts.append(context)
            if context.lap == 3:
                return (IncidentObservationV127(
                    "engine-inspection-3", 3, "inspection", ("CAR-01",)
                ),)
            return ()

        def policy(context):
            policy_contexts.append(context)
            return SafetyCarDecisionV127(
                active=bool(context.incidents.incidents),
                reason="explicit-test-policy",
                incident_ids=tuple(x.incident_id for x in context.incidents.incidents),
            )

        result = run_incident_driven_race_v127(
            cars, cfg, incident_source=incident_source, safety_car_policy=policy
        )
        self.assertEqual([x.lap for x in source_contexts], [1, 2, 3, 4, 5])
        self.assertEqual(
            [(len(x.previous_standings), len(x.previous_physics_ledger), len(x.previous_pit_events))
             for x in source_contexts],
            [(0, 0, 0), (18, 18, 0), (18, 18, 18), (18, 18, 0), (18, 18, 0)],
        )
        lap_three = source_contexts[2]
        self.assertEqual(len(lap_three.previous_physics_ledger[0].engine_health), 4)
        self.assertGreaterEqual(lap_three.previous_physics_ledger[0].fuel_after_kg, 0)
        self.assertGreaterEqual(lap_three.previous_physics_ledger[0].tyre_wear_after, 0)
        self.assertEqual(lap_three.previous_pit_events[0].lap, 2)
        self.assertTrue(source_contexts[3].previous_safety_car_active)
        self.assertEqual(len(result.race.final_standings), 18)
        self.assertEqual(len(result.race.physics_ledger), 5 * 18)
        self.assertEqual(
            [row.lap for row in result.race.physics_ledger if row.safety_car],
            [3] * 18,
        )
        self.assertEqual([x.active for x in result.decisions], [False, False, True, False, False])
        decision_by_lap = {item.lap: item.active for item in result.decisions}
        for row in result.race.physics_ledger:
            self.assertEqual(row.safety_car, decision_by_lap[row.lap])
        self.assertEqual(
            [sum(row.safety_car for row in result.race.physics_ledger if row.lap == lap)
             for lap in range(1, 6)],
            [0, 0, 18, 0, 0],
        )
        self.assertEqual(len(policy_contexts), 5)
        self.assertEqual(cfg.safety_car_laps, ())

    def test_rejects_non_tuple_incident_car_ids(self):
        cars = grid()
        with self.assertRaisesRegex(TypeError, "must be a tuple"):
            run_incident_driven_race_v127(
                cars, config(cars),
                incident_source=lambda context: (
                    IncidentObservationV127(
                        "bad-container", context.lap, "inspection", ["CAR-01"]
                    ),
                ),
                safety_car_policy=lambda context: SafetyCarDecisionV127(
                    False, "explicit-no-deployment"
                ),
            )

    def test_rejects_duplicate_car_ids_inside_incident(self):
        cars = grid()
        with self.assertRaisesRegex(ValueError, "must be unique"):
            run_incident_driven_race_v127(
                cars, config(cars),
                incident_source=lambda context: (
                    IncidentObservationV127(
                        "duplicate-car", context.lap, "collision",
                        ("CAR-01", "CAR-01")
                    ),
                ),
                safety_car_policy=lambda context: SafetyCarDecisionV127(
                    False, "explicit-no-deployment"
                ),
            )

    def test_rejects_incident_from_wrong_lap(self):
        cars = grid()
        with self.assertRaisesRegex(ValueError, "must match"):
            run_incident_driven_race_v127(
                cars, config(cars),
                incident_source=lambda context: (
                    IncidentObservationV127("wrong-lap", context.lap + 1, "unknown"),
                ),
                safety_car_policy=lambda context: SafetyCarDecisionV127(
                    False, "explicit-no-deployment"
                ),
            )

    def test_rejects_unknown_car_reference(self):
        cars = grid()
        with self.assertRaisesRegex(ValueError, "unknown car"):
            run_incident_driven_race_v127(
                cars, config(cars),
                incident_source=lambda context: (
                    IncidentObservationV127("bad-car", context.lap, "stopped", ("NOT-A-CAR",)),
                ),
                safety_car_policy=lambda context: SafetyCarDecisionV127(
                    False, "explicit-no-deployment"
                ),
            )

    def test_rejects_policy_reference_to_nonexistent_incident(self):
        cars = grid()
        with self.assertRaisesRegex(ValueError, "outside the current lap"):
            run_incident_driven_race_v127(
                cars, config(cars),
                incident_source=lambda context: (),
                safety_car_policy=lambda context: SafetyCarDecisionV127(
                    True, "bad-reference", ("not-in-this-lap",)
                ),
            )

    def test_rejects_duplicate_incident_ids_in_safety_car_decision(self):
        cars = grid()
        with self.assertRaisesRegex(ValueError, "must be unique"):
            run_incident_driven_race_v127(
                cars, config(cars),
                incident_source=lambda context: (
                    IncidentObservationV127("incident-1", context.lap, "inspection"),
                ),
                safety_car_policy=lambda context: SafetyCarDecisionV127(
                    True, "duplicate-reference", ("incident-1", "incident-1")
                ),
            )

    def test_rejects_non_tuple_safety_car_incident_ids(self):
        cars = grid()
        with self.assertRaisesRegex(TypeError, "must be a tuple"):
            run_incident_driven_race_v127(
                cars, config(cars),
                incident_source=lambda context: (),
                safety_car_policy=lambda context: SafetyCarDecisionV127(
                    True, "invalid-reference-container", ["incident-1"]
                ),
            )

    def test_requires_both_explicit_dependencies(self):
        cars = grid()
        with self.assertRaisesRegex(TypeError, "callable"):
            run_incident_driven_race_v127(
                cars, config(cars), incident_source=None,
                safety_car_policy=lambda context: SafetyCarDecisionV127(
                    False, "explicit-no-deployment"
                ),
            )


    def test_finish_order_prioritizes_laps_over_crossing_time(self):
        # CAR-03 crosses the line for lap 69 before CAR-02 crosses for lap 70.
        # CAR-03 must still be classified behind CAR-02 because it completed
        # fewer laps when the finish phase was complete.
        cars = grid()
        base_times = {
            "CAR-01": 70.0,
            "CAR-02": 70.8,
            "CAR-03": 71.2,
            "CAR-04": 72.4,
        }
        cars = tuple(
            replace(car, base_lap_time_s=base_times.get(car.car_id, 75.0),
                    initial_fuel_kg=500.0)
            for car in cars
        )
        cfg = replace(
            config(cars),
            race_laps=70,
            pit_plans=tuple(PitPlanV91(35, car.car_id, "Soft") for car in cars),
        )
        result = run_incident_driven_race_v127(
            cars, cfg,
            incident_source=lambda context: (),
            safety_car_policy=lambda context: SafetyCarDecisionV127(
                False, "explicit-finish-order-test"
            ),
        )

        standings = result.race.final_standings
        by_id = {row.car_id: row for row in standings}
        self.assertEqual(len(standings), 18)
        self.assertEqual(by_id["CAR-01"].completed_laps, 70)
        self.assertEqual(by_id["CAR-02"].completed_laps, 70)
        self.assertEqual(by_id["CAR-03"].completed_laps, 69)
        self.assertEqual(by_id["CAR-04"].completed_laps, 68)
        self.assertLess(by_id["CAR-03"].elapsed_s, by_id["CAR-02"].elapsed_s)
        self.assertLess(by_id["CAR-02"].position, by_id["CAR-03"].position)
        self.assertLess(by_id["CAR-03"].position, by_id["CAR-04"].position)
        completed = [row.completed_laps for row in standings]
        self.assertEqual(completed, sorted(completed, reverse=True))
        for lap_count in set(completed):
            same_lap = [row.elapsed_s for row in standings
                        if row.completed_laps == lap_count]
            self.assertEqual(same_lap, sorted(same_lap))

    def test_seventy_lap_18_car_loop_keeps_context_and_physics_synchronized(self):
        # Synthetic integration acceptance: this checks loop depth and data
        # hand-off only; it does not define incident probabilities or race rules.
        cars = tuple(replace(car, initial_fuel_kg=500.0) for car in grid())
        cfg = replace(
            config(cars),
            race_laps=70,
            pit_plans=tuple(PitPlanV91(35, car.car_id, "Soft") for car in cars),
        )
        seen = []

        def source(context):
            seen.append(context)
            return ()

        def policy(context):
            return SafetyCarDecisionV127(False, "explicit-qa-no-deployment")

        result = run_incident_driven_race_v127(
            cars, cfg, incident_source=source, safety_car_policy=policy
        )

        self.assertEqual(len(seen), 70)
        self.assertEqual([context.lap for context in seen], list(range(1, 71)))
        self.assertEqual([len(x.previous_standings) for x in seen],
                         [0] + [18] * 69)
        self.assertEqual([len(x.previous_physics_ledger) for x in seen],
                         [0] + [18] * 69)
        for lap, context in enumerate(seen, start=1):
            if lap == 1:
                self.assertEqual(context.previous_standings, ())
                self.assertEqual(context.previous_physics_ledger, ())
            else:
                self.assertTrue(all(row.lap == lap - 1
                                    for row in context.previous_standings))
                self.assertTrue(all(row.lap == lap - 1
                                    for row in context.previous_physics_ledger))
                self.assertEqual(len({row.car_id for row in context.previous_standings}), 18)
                self.assertEqual(len({row.car_id for row in context.previous_physics_ledger}), 18)
            expected_pits = 18 if lap == 36 else 0
            self.assertEqual(len(context.previous_pit_events), expected_pits)
            self.assertFalse(context.previous_safety_car_active)

        self.assertEqual(len(result.race.final_standings), 18)
        self.assertEqual(len(result.race.physics_ledger), 70 * 18)
        self.assertEqual(len(result.race.decisions), 70 * 18)
        self.assertEqual(len(result.race.pit_events), 18)
        self.assertEqual(len(result.decisions), 70)
        self.assertEqual({event.lap for event in result.race.pit_events}, {35})
        self.assertEqual({event.car_id for event in result.race.pit_events},
                         {car.car_id for car in cars})
        self.assertTrue(all(event.compound_fitted == "Soft"
                            for event in result.race.pit_events))
        self.assertTrue(all(row.fuel_after_kg >= 0
                            for row in result.race.physics_ledger))
        self.assertTrue(all(not row.safety_car for row in result.race.physics_ledger))
        # The classification is frozen at the leader's finish clock:
        # cars still on the same lap may correctly have 69 completed laps.
        completed = [row.completed_laps for row in result.race.final_standings]
        self.assertEqual(max(completed), 70)
        self.assertTrue(all(69 <= laps <= 70 for laps in completed), completed)
        self.assertTrue(all(row.pit_stops == 1 for row in result.race.final_standings))
        self.assertTrue(all(row.compound == "Soft" for row in result.race.final_standings))


if __name__ == "__main__":
    unittest.main(verbosity=2)
