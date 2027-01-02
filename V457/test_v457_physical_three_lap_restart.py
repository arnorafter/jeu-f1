import csv
import unittest
from pathlib import Path

from f1_driver_ai_v51 import DriverProfileV51
from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91, PitPlanV91
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_incident_physical_context_v127 import (
    IncidentObservationV127,
    run_incident_driven_race_v127,
)
from safety_car_restart_policy_v455 import SafetyCarRestartActionV455 as Action
from safety_car_policy_bridge_v456 import SafetyCarPolicyBridgeV456

ROOT = Path(__file__).resolve().parents[1]
ROSTER = ROOT / "V91" / "V53_official_driver_roster.csv"


def grid(initial_fuel_kg=110.0):
    with ROSTER.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    return tuple(
        RaceCarV91(
            f"CAR-{index:02d}", DriverProfileV51.from_mapping(row),
            91.0 + (index % 6) * 0.04, initial_fuel_kg, "Medium",
            crew_skill=70, pace_variation_s=0.0,
        )
        for index, row in enumerate(rows, 1)
    )


class V457PhysicalRestartIntegrationTests(unittest.TestCase):
    def test_v455_v456_v127_v101_execute_three_extra_laps_for_all_18_cars(self):
        cars = grid()
        config = RaceConfigV91(
            race_laps=4,
            circuit=CircuitProfile("V457 synthetic restart test", 5.0),
            weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
            pit_lane_loss_s=18.0,
            safety_car_laps=(),
            pit_plans=tuple(PitPlanV91(2, car.car_id, "Soft") for car in cars),
            seed=20270102,
        )
        bridge = SafetyCarPolicyBridgeV456(
            lambda context: bool(context.incidents.incidents)
        )

        def incidents(context):
            if context.lap in (4, 6):
                return (IncidentObservationV127(
                    f"late-race-blockage-{context.lap}", context.lap,
                    "blocked-car", ("CAR-01", "CAR-02")
                ),)
            return ()

        result = run_incident_driven_race_v127(
            cars,
            config,
            incident_source=incidents,
            safety_car_policy=bridge,
        )

        self.assertEqual(len(result.race.final_standings), 18)
        self.assertEqual(len(result.race.physics_ledger), 7 * 18)
        self.assertEqual({row.lap for row in result.race.physics_ledger}, set(range(1, 8)))
        self.assertEqual(len(result.lap_contexts), 7)
        self.assertEqual([context.lap for context in result.lap_contexts], list(range(1, 8)))
        self.assertTrue(all(row.completed_laps == 7 for row in result.race.final_standings))

        # The intervention lap is neutralised; the three added laps are racing laps.
        for lap in range(1, 8):
            rows = [row for row in result.race.physics_ledger if row.lap == lap]
            self.assertEqual(len(rows), 18)
            self.assertEqual(
                {row.safety_car for row in rows},
                {lap == 4},
            )

        self.assertEqual(len(bridge.records), 7)
        self.assertEqual(bridge.records[3].lap, 4)
        self.assertEqual(
            bridge.records[3].restart_action,
            Action.RED_FLAG_THREE_LAP_RESTART,
        )
        self.assertEqual(bridge.records[3].restart_laps, 3)
        self.assertEqual(
            [record.lap for record in bridge.records[4:]],
            [5, 6, 7],
        )
        self.assertTrue(all(not record.engine_safety_car_active
                            for record in bridge.records[4:]))
        self.assertTrue(all(record.restart_laps == 0
                            for record in bridge.records[4:]))
        # A second incident requests another deployment on lap 6, but V456
        # keeps the three-lap restart fixed and V101 continues racing.
        self.assertTrue(bridge.records[5].deployed)
        self.assertFalse(bridge.records[5].engine_safety_car_active)
        self.assertIn("red_flag_three_lap_restart", result.decisions[3].reason)


    def test_prior_safety_car_does_not_block_late_restart_and_repeat_is_ignored(self):
        cars = grid(initial_fuel_kg=500.0)
        config = RaceConfigV91(
            race_laps=60,
            circuit=CircuitProfile("V457 prior-SC integration", 5.0),
            weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
            pit_lane_loss_s=18.0,
            safety_car_laps=(),
            pit_plans=tuple(PitPlanV91(30, car.car_id, "Soft") for car in cars),
            seed=20270102,
        )
        bridge = SafetyCarPolicyBridgeV456(
            lambda context: bool(context.incidents.incidents)
        )

        def incidents(context):
            if context.lap in (12, 59, 60):
                return (IncidentObservationV127(
                    f"prior-and-late-sc-{context.lap}", context.lap,
                    "blocked-car", ("CAR-01", "CAR-02")
                ),)
            return ()

        result = run_incident_driven_race_v127(
            cars, config, incident_source=incidents, safety_car_policy=bridge
        )

        self.assertEqual(len(result.race.final_standings), 18)
        self.assertEqual(len(result.race.physics_ledger), 62 * 18)
        self.assertTrue(all(row.completed_laps == 62
                            for row in result.race.final_standings))
        self.assertEqual(
            {row.lap for row in result.race.physics_ledger if row.safety_car},
            {12, 59},
        )
        self.assertEqual(bridge.records[11].restart_action, Action.NORMAL_SAFETY_CAR)
        self.assertEqual(bridge.records[58].restart_action,
                         Action.RED_FLAG_THREE_LAP_RESTART)
        self.assertEqual(bridge.records[58].restart_laps, 3)
        self.assertEqual([row.lap for row in bridge.records[59:]], [60, 61, 62])
        self.assertTrue(bridge.records[59].deployed)
        self.assertTrue(all(not row.engine_safety_car_active
                            for row in bridge.records[59:]))
        self.assertTrue(all(row.restart_laps == 0 for row in bridge.records[59:]))


    def test_full_distance_restart_at_laps_58_59_and_60(self):
        for intervention_lap in (58, 59, 60):
            with self.subTest(intervention_lap=intervention_lap):
                cars = grid(initial_fuel_kg=500.0)
                config = RaceConfigV91(
                    race_laps=60,
                    circuit=CircuitProfile("V457 60-lap boundary test", 5.0),
                    weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
                    pit_lane_loss_s=18.0,
                    safety_car_laps=(),
                    pit_plans=tuple(PitPlanV91(30, car.car_id, "Soft") for car in cars),
                    seed=20270102 + intervention_lap,
                )
                bridge = SafetyCarPolicyBridgeV456(
                    lambda context: bool(context.incidents.incidents)
                )

                def incidents(context):
                    if context.lap in (intervention_lap, intervention_lap + 1):
                        return (IncidentObservationV127(
                            f"late-race-{context.lap}", context.lap,
                            "blocked-car", ("CAR-01", "CAR-02")
                        ),)
                    return ()

                result = run_incident_driven_race_v127(
                    cars, config, incident_source=incidents, safety_car_policy=bridge
                )
                expected_finish = intervention_lap + 3
                self.assertEqual(len(result.race.final_standings), 18)
                self.assertEqual(len(result.race.physics_ledger), expected_finish * 18)
                self.assertTrue(all(
                    row.completed_laps == expected_finish
                    for row in result.race.final_standings
                ))
                self.assertEqual(
                    {row.lap for row in result.race.physics_ledger if row.safety_car},
                    {intervention_lap},
                )
                trigger_record = bridge.records[intervention_lap - 1]
                self.assertEqual(trigger_record.restart_action,
                                 Action.RED_FLAG_THREE_LAP_RESTART)
                self.assertEqual(trigger_record.restart_laps, 3)
                restart_records = bridge.records[intervention_lap:expected_finish]
                self.assertEqual(
                    [record.lap for record in restart_records],
                    list(range(intervention_lap + 1, expected_finish + 1)),
                )
                self.assertTrue(all(not record.engine_safety_car_active
                                    for record in restart_records))
                self.assertTrue(restart_records[0].deployed)
                self.assertEqual(len(restart_records), 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
