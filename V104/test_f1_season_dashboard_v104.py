import json
import unittest

from f1_safety_car_orchestration_v98 import SafetyCarPlanV98
from f1_safety_car_season_v103 import run_safety_car_season_v103
from f1_safety_car_season_v103 import GrandPrixPlanV103
from test_f1_safety_car_season_v103 import official_cars, gp_plan
from f1_season_dashboard_v104 import (
    build_season_dashboard_v104, serialize_season_dashboard_v104,
)


class V104SeasonDashboardTests(unittest.TestCase):
    def test_builds_ui_ready_rounds_and_championship_tables(self):
        cars = official_cars()
        season = run_safety_car_season_v103((
            gp_plan("Abu Dhabi", cars, True),
            gp_plan("Monza", cars, False),
        ))
        payload = build_season_dashboard_v104(season)
        self.assertEqual(payload["schema_version"], 1)
        self.assertEqual(payload["completed_grands_prix"], 2)
        self.assertEqual(payload["grand_prix_order"], ["Abu Dhabi", "Monza"])
        self.assertEqual(len(payload["rounds"]), 2)
        self.assertEqual(len(payload["rounds"][0]["classification"]), 18)
        self.assertEqual(payload["rounds"][0]["safety_car_laps"], [2, 3, 4])
        self.assertEqual(payload["rounds"][1]["safety_car_laps"], [])
        self.assertEqual(len(payload["driver_championship"]), 18)
        self.assertEqual(len(payload["team_championship"]), 6)
        self.assertEqual(payload["points_totals"]["drivers"],
                         payload["points_totals"]["teams"])
        self.assertEqual(payload["safety_car_summary"], {
            "rounds_with_safety_car": 1,
            "total_active_laps": 3,
            "total_transitions": 4,
        })

    def test_dashboard_carries_historical_reference_as_non_physics_metadata(self):
        from dataclasses import replace
        cars = official_cars()
        plan = gp_plan("Abu Dhabi", cars, False)
        reference = {"gp": "Abu Dhabi", "median_lap_s": 92.5, "status": "historical_reference_available"}
        season = run_safety_car_season_v103((replace(plan, historical_reference=reference),))
        payload = build_season_dashboard_v104(season)
        self.assertEqual(payload["rounds_with_historical_reference"], 1)
        self.assertEqual(payload["rounds"][0]["historical_reference"], reference)
        self.assertIn("never overrides", payload["historical_reference_policy"])

    def test_serialization_is_deterministic_and_json_roundtrips(self):
        cars = official_cars()
        season = run_safety_car_season_v103((
            gp_plan("Abu Dhabi", cars, True),
            gp_plan("Monza", cars, False),
        ))
        first = serialize_season_dashboard_v104(season)
        second = serialize_season_dashboard_v104(season)
        self.assertEqual(first, second)
        self.assertEqual(json.loads(first), build_season_dashboard_v104(season))

    def test_rejects_mismatched_transition_groups(self):
        from dataclasses import replace
        cars = official_cars()
        season = run_safety_car_season_v103((gp_plan("Abu Dhabi", cars, True),))
        broken = replace(season, safety_car_transitions=())
        with self.assertRaisesRegex(ValueError, "transition groups"):
            build_season_dashboard_v104(broken)


if __name__ == "__main__":
    unittest.main()
