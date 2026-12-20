import csv
import unittest
from pathlib import Path

from f1_driver_ai_v51 import DriverProfileV51
from f1_integrated_race_engine_v91 import (
    RaceCarV91, RaceConfigV91, PitPlanV91,
)
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_incident_driven_safety_car_v126 import (
    IncidentObservationV126, SafetyCarDecisionV126,
)
from f1_incident_live_context_v127 import (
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
        race_laps=4,
        circuit=CircuitProfile("V127 live-context QA circuit", 5.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
        pit_lane_loss_s=18.0,
        safety_car_laps=(),
        pit_plans=tuple(PitPlanV91(2, car.car_id, "Soft") for car in cars),
        seed=20261220,
    )


class V127LiveIncidentContextTests(unittest.TestCase):
    def test_incident_source_receives_previous_standings_ledger_and_pits(self):
        cars = grid()
        observed = []

        def incident_source(lap, standings, ledger, pit_events):
            observed.append((lap, len(standings), len(ledger), len(pit_events)))
            if lap == 2:
                return (
                    IncidentObservationV126(
                        incident_id="qa-incident-lap-2",
                        lap=lap,
                        incident_type="qa-mechanical-observation",
                        involved_car_ids=("CAR-01",),
                    ),
                )
            return ()

        def policy(context):
            self.assertEqual(len(context.previous_standings), 18 if context.lap > 1 else 0)
            self.assertEqual(len(context.previous_physics_ledger), 18 if context.lap > 1 else 0)
            if context.lap == 2:
                self.assertEqual(len(context.incidents.incidents), 1)
                return SafetyCarDecisionV126(
                    active=True,
                    reason="QA-only policy fixture",
                    incident_ids=("qa-incident-lap-2",),
                )
            return SafetyCarDecisionV126(
                active=False,
                reason="No QA event selected for this lap",
            )

        result = run_incident_driven_race_v127(
            cars, config(cars),
            incident_source=incident_source,
            safety_car_policy=policy,
        )

        self.assertEqual(
            observed,
            [(1, 0, 0, 0), (2, 18, 18, 0), (3, 18, 18, 18), (4, 18, 18, 0)],
        )
        self.assertEqual(len(result.race.final_standings), 18)
        self.assertEqual(len(result.race.physics_ledger), 4 * 18)
        self.assertEqual(
            [row.lap for row in result.race.physics_ledger if row.safety_car],
            [2] * 18,
        )
        self.assertEqual(
            [decision.previous_safety_car_active for decision in ()],
            [],
        )
        self.assertEqual([row.active for row in result.decisions], [False, True, False, False])
        self.assertEqual(result.decisions[1].incident_ids, ("qa-incident-lap-2",))
        self.assertIn("no probability", result.note)

    def test_policy_receives_previous_safety_car_state(self):
        cars = grid()
        states = []

        def policy(context):
            states.append((context.lap, context.previous_safety_car_active))
            return SafetyCarDecisionV126(
                active=context.lap == 2,
                reason="deterministic QA state transition",
            )

        result = run_incident_driven_race_v127(
            cars, config(cars),
            incident_source=lambda lap, standings, ledger, pits: (),
            safety_car_policy=policy,
        )
        self.assertEqual(states, [(1, False), (2, False), (3, True), (4, False)])
        self.assertEqual(len(result.decisions), 4)

    def test_rejects_incident_for_unknown_car(self):
        cars = grid()

        def incident_source(lap, standings, ledger, pits):
            if lap == 1:
                return (
                    IncidentObservationV126(
                        incident_id="bad-car",
                        lap=lap,
                        incident_type="qa",
                        involved_car_ids=("UNKNOWN-CAR",),
                    ),
                )
            return ()

        with self.assertRaisesRegex(ValueError, "unknown car"):
            run_incident_driven_race_v127(
                cars, config(cars),
                incident_source=incident_source,
                safety_car_policy=lambda context: SafetyCarDecisionV126(
                    active=False, reason="QA only"
                ),
            )

    def test_both_live_dependencies_are_required(self):
        cars = grid()
        with self.assertRaisesRegex(TypeError, "requires callable"):
            run_incident_driven_race_v127(
                cars, config(cars),
                incident_source=None,
                safety_car_policy=lambda context: SafetyCarDecisionV126(
                    active=False, reason="QA only"
                ),
            )


if __name__ == "__main__":
    unittest.main()
