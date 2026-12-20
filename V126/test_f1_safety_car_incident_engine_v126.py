import csv
import unittest
from pathlib import Path

from f1_driver_ai_v51 import DriverProfileV51
from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91, PitPlanV91
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_incident_driven_safety_car_v126 import (
    IncidentObservationV126,
    SafetyCarDecisionV126,
    run_incident_driven_race_v126,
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
        circuit=CircuitProfile("V126 contract test circuit", 5.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
        pit_lane_loss_s=18.0,
        safety_car_laps=(),
        pit_plans=tuple(PitPlanV91(2, car.car_id, "Soft") for car in cars),
        seed=20261220,
    )


class V126IncidentDrivenContractTests(unittest.TestCase):
    def test_live_incidents_and_policy_drive_v101_each_lap(self):
        cars = grid()
        cfg = config(cars)
        source_calls = []
        policy_calls = []

        def incident_source(lap, standings):
            source_calls.append((lap, len(standings)))
            if lap == 3:
                return (IncidentObservationV126(
                    "incident-3-a", lap, "car-stopped", ("CAR-01",)
                ),)
            return ()

        def policy(context):
            policy_calls.append((
                context.lap,
                context.previous_safety_car_active,
                len(context.previous_standings),
                tuple(x.incident_id for x in context.incidents.incidents),
            ))
            # Test policy only: no production trigger criteria are encoded in V126.
            return SafetyCarDecisionV126(
                active=context.lap in (3, 4),
                reason="test-policy-explicit-decision",
                incident_ids=("incident-3-a",) if context.lap == 3 else (),
            )

        result = run_incident_driven_race_v126(
            cars, cfg, incident_source=incident_source, safety_car_policy=policy
        )
        self.assertEqual(source_calls, [(1, 0), (2, 18), (3, 18), (4, 18), (5, 18)])
        self.assertEqual([x[0] for x in policy_calls], [1, 2, 3, 4, 5])
        self.assertEqual(policy_calls[3][1], True)
        self.assertEqual(len(result.race.final_standings), 18)
        self.assertEqual(len(result.race.physics_ledger), 5 * 18)
        self.assertEqual(
            [row.lap for row in result.race.physics_ledger if row.safety_car],
            [lap for lap in (3, 4) for _ in range(18)],
        )
        self.assertEqual(result.incident_frames[2].incidents[0].incident_id, "incident-3-a")
        self.assertEqual([d.active for d in result.decisions], [False, False, True, True, False])

    def test_rejects_incident_from_wrong_lap(self):
        cars = grid()
        with self.assertRaisesRegex(ValueError, "must match"):
            run_incident_driven_race_v126(
                cars, config(cars),
                incident_source=lambda lap, standings: (
                    IncidentObservationV126("wrong-lap", lap + 1, "unknown"),
                ),
                safety_car_policy=lambda context: SafetyCarDecisionV126(
                    False, "explicit-no-deployment"
                ),
            )

    def test_rejects_unknown_car_reference(self):
        cars = grid()
        with self.assertRaisesRegex(ValueError, "unknown car"):
            run_incident_driven_race_v126(
                cars, config(cars),
                incident_source=lambda lap, standings: (
                    IncidentObservationV126("bad-car", lap, "car-stopped", ("NOT-A-CAR",)),
                ),
                safety_car_policy=lambda context: SafetyCarDecisionV126(
                    False, "explicit-no-deployment"
                ),
            )

    def test_rejects_policy_reference_to_nonexistent_incident(self):
        cars = grid()
        with self.assertRaisesRegex(ValueError, "outside the current lap"):
            run_incident_driven_race_v126(
                cars, config(cars),
                incident_source=lambda lap, standings: (),
                safety_car_policy=lambda context: SafetyCarDecisionV126(
                    True, "bad-reference", ("not-in-this-lap",)
                ),
            )

    def test_source_configuration_is_not_mutated(self):
        cars = grid()
        cfg = config(cars)
        before = (cfg.safety_car_laps, cfg.pit_plans, cfg.seed)
        run_incident_driven_race_v126(
            cars, cfg,
            incident_source=lambda lap, standings: (),
            safety_car_policy=lambda context: SafetyCarDecisionV126(
                False, "explicit-no-deployment"
            ),
        )
        self.assertEqual((cfg.safety_car_laps, cfg.pit_plans, cfg.seed), before)


if __name__ == "__main__":
    unittest.main(verbosity=2)
