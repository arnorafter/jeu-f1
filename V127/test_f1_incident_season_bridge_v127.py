import csv
import unittest
from pathlib import Path
from dataclasses import replace

from f1_driver_ai_v51 import DriverProfileV51
from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91, PitPlanV91
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_incident_physical_context_v127 import (
    IncidentObservationV127, SafetyCarDecisionV127, SafetyCarPolicyContextV127,
)
from f1_season_incident_bridge_v127 import (
    GrandPrixPlanV127, run_incident_driven_season_v127,
    simulate_classified_incident_race_v127,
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


def plan(gp, cars, *, trigger_lap=3):
    cfg = RaceConfigV91(
        race_laps=5,
        circuit=CircuitProfile(f"{gp} V127 test", 5.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
        pit_lane_loss_s=18.0,
        safety_car_laps=(),
        pit_plans=tuple(PitPlanV91(2, car.car_id, "Soft") for car in cars),
        seed=20261220,
    )
    def source(context):
        if context.lap == trigger_lap:
            return (IncidentObservationV127(
                f"{gp}-incident-{trigger_lap}", trigger_lap, "car-stopped", ("CAR-01",)
            ),)
        return ()
    def policy(context: SafetyCarPolicyContextV127):
        active = context.race_state.lap == trigger_lap
        incident_ids = (f"{gp}-incident-{trigger_lap}",) if active else ()
        return SafetyCarDecisionV127(active, "explicit-test-policy", incident_ids)
    return GrandPrixPlanV127(gp, cars, cfg, source, policy)


class V127IncidentSeasonBridgeTests(unittest.TestCase):
    def test_incident_driven_race_flows_through_frozen_v95_points(self):
        cars = official_cars()
        p = plan("Abu Dhabi", cars)
        result = simulate_classified_incident_race_v127(
            cars, p.config, "Abu Dhabi",
            incident_source=p.incident_source,
            safety_car_policy=p.safety_car_policy,
        )
        self.assertEqual(len(result.classified.classification), 18)
        self.assertEqual(tuple(x.points for x in result.classified.classification[:6]),
                         (10.0, 6.0, 4.0, 3.0, 2.0, 1.0))
        self.assertEqual(len(result.incident_result.race.physics_ledger), 5 * 18)
        self.assertTrue(all(row.safety_car for row in result.incident_result.race.physics_ledger
                            if row.lap == 3))

    def test_two_rounds_aggregate_both_championships(self):
        cars = official_cars()
        result = run_incident_driven_season_v127((
            plan("Abu Dhabi", cars), plan("Monza", cars, trigger_lap=4)
        ))
        self.assertEqual(result.championship.completed_grands_prix, 2)
        self.assertEqual(result.championship.grand_prix, ("Abu Dhabi", "Monza"))
        self.assertEqual(len(result.classified_races), 2)
        self.assertEqual(len(result.championship.drivers), 18)
        self.assertEqual(len(result.championship.teams), 6)
        self.assertEqual(len(result.incident_results[0].decisions), 5)
        self.assertEqual(len(result.incident_results[1].decisions), 5)
        self.assertEqual(sum(x.points for x in result.championship.drivers),
                         sum(x.points for x in result.championship.teams))

    def test_rejects_duplicate_gp_and_roster_change_before_execution(self):
        cars = official_cars()
        with self.assertRaisesRegex(ValueError, "duplicate Grand Prix"):
            run_incident_driven_season_v127((plan("Monza", cars), plan("Monza", cars)))
        changed = list(cars)
        changed[-1] = replace(changed[-1], profile=replace(changed[-1].profile, team="Ferrari"))
        with self.assertRaisesRegex(ValueError, "roster differs"):
            run_incident_driven_season_v127((
                plan("Abu Dhabi", cars), plan("Monza", tuple(changed))
            ))

    def test_requires_explicit_incident_source_and_policy(self):
        cars = official_cars()
        p = plan("Abu Dhabi", cars)
        with self.assertRaises(TypeError):
            simulate_classified_incident_race_v127(
                cars, p.config, "Abu Dhabi",
                incident_source=None, safety_car_policy=p.safety_car_policy,
            )


    def test_all_18_approved_rounds_flow_through_incident_to_championship_pipeline(self):
        cars = official_cars()
        gps = (
            "Abu Dhabi", "Mexico", "Canada", "Brazil", "Australia",
            "Great Britain", "Monza", "Imola", "Barcelona-Catalunya",
            "Red Bull Ring", "Hockenheim", "Nürburgring", "Zandvoort",
            "Suzuka", "Spa-Francorchamps", "Sakhir", "Austin", "Shanghai",
        )
        plans = []
        for index, gp in enumerate(gps):
            trigger_lap = 2 + (index % 3)
            cfg = RaceConfigV91(
                race_laps=5,
                circuit=CircuitProfile(f"{gp} QA profile", 5.0),
                weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
                pit_lane_loss_s=18.0,
                safety_car_laps=(),
                pit_plans=tuple(PitPlanV91(2, car.car_id, "Soft") for car in cars),
                seed=20261220 + index,
            )

            def source(context, gp=gp, trigger_lap=trigger_lap):
                if context.lap == trigger_lap:
                    return (IncidentObservationV127(
                        f"{gp}-qa-incident-{trigger_lap}",
                        trigger_lap,
                        "qa-only-incident",
                        ("CAR-01",),
                    ),)
                return ()

            def policy(context, gp=gp, trigger_lap=trigger_lap):
                active = context.race_state.lap == trigger_lap
                incident_ids = (f"{gp}-qa-incident-{trigger_lap}",) if active else ()
                return SafetyCarDecisionV127(
                    active, "18-round QA fixture only", incident_ids
                )

            plans.append(GrandPrixPlanV127(gp, cars, cfg, source, policy))

        result = run_incident_driven_season_v127(tuple(plans))
        self.assertEqual(result.championship.completed_grands_prix, 18)
        self.assertEqual(result.championship.grand_prix, gps)
        self.assertEqual(len(result.classified_races), 18)
        self.assertEqual(len(result.incident_results), 18)
        self.assertEqual(len(result.championship.drivers), 18)
        self.assertEqual(len(result.championship.teams), 6)
        self.assertTrue(all(len(item.race.physics_ledger) == 5 * 18
                            for item in result.incident_results))
        self.assertEqual(
            sum(row.points for row in result.championship.drivers),
            sum(row.points for row in result.championship.teams),
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
