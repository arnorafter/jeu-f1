from __future__ import annotations

import copy
import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V242.session_specific_setup_optima_v242 import (
    SHARED_PARAMETERS, SESSION_SPECIFIC_PARAMETERS, _resolve_hidden_optima_v242,
)
from V244.setup_optima_snapshot_adapter_v244 import (
    SnapshotAdapterError,
    build_shared_target_records_v244,
    calculate_setup_penalty_v244,
    load_seed_snapshots_v244,
    validate_engine_calibration_v244,
)

WEATHERS = ("DRY", "WET", "SOAKED")


def synthetic_engine_calibration():
    """Synthetic values are test fixtures only; never used as game targets."""
    rows = []
    for gp_index, gp in enumerate(OFFICIAL_GPS):
        for weather_index, weather in enumerate(WEATHERS):
            for parameter_index, parameter in enumerate(SESSION_SPECIFIC_PARAMETERS):
                for session, base in (("QUALIFYING", 76), ("RACE", 62)):
                    rows.append({
                        "gp": gp, "season": 2027, "weather": weather,
                        "session": session, "parameter": parameter,
                        "optimal_value": base + ((gp_index + weather_index + parameter_index) % 8),
                        "status": "APPROVED",
                        "source": "SYNTHETIC_TEST_FIXTURE_ONLY",
                    })
    return rows


class V244SnapshotAdapterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshots = load_seed_snapshots_v244()

    def test_reads_real_immutable_snapshots_and_builds_324_shared_targets(self):
        before = copy.deepcopy(self.snapshots)
        records = build_shared_target_records_v244(self.snapshots, season=2027)
        self.assertEqual(len(records), 18 * 3 * 6)
        self.assertEqual(self.snapshots, before)
        for gp in OFFICIAL_GPS:
            for weather in WEATHERS:
                subset = [r for r in records if r["gp"] == gp and r["weather"] == weather]
                self.assertEqual({r["parameter"] for r in subset}, set(SHARED_PARAMETERS))
                self.assertTrue(all(r["status"] == "APPROVED" for r in subset))

    def test_real_shared_targets_are_identical_between_sessions(self):
        shared = build_shared_target_records_v244(self.snapshots, season=2027)
        engine = synthetic_engine_calibration()
        for gp in OFFICIAL_GPS:
            for weather in WEATHERS:
                qualifying = _resolve_hidden_optima_v242(
                    shared + engine, gp=gp, season=2027, weather=weather, session="QUALIFYING"
                )
                race = _resolve_hidden_optima_v242(
                    shared + engine, gp=gp, season=2027, weather=weather, session="RACE"
                )
                for parameter in SHARED_PARAMETERS:
                    self.assertEqual(qualifying[parameter], race[parameter])
                for parameter in SESSION_SPECIFIC_PARAMETERS:
                    self.assertNotEqual(qualifying[parameter], race[parameter])

    def test_calculation_uses_real_snapshots_and_does_not_expose_optima(self):
        selected = {name: 50 for name in (
            "front_wing", "rear_wing", "ride_height", "engine_race_mode",
            "engine_qualifying_mode", "suspension", "brake_balance", "differential"
        )}
        result = calculate_setup_penalty_v244(
            selected, self.snapshots, synthetic_engine_calibration(),
            gp="Monza", season=2027, weather="DRY", session="RACE",
        )
        self.assertEqual(result["version"], "V242")
        self.assertFalse(result["hidden_optima_exposed"])
        self.assertFalse(result["parameter_breakdown_exposed"])
        self.assertNotIn("hidden_optima", result)

    def test_missing_engine_calibration_fails_closed(self):
        with self.assertRaisesRegex(SnapshotAdapterError, "216 targets"):
            validate_engine_calibration_v244(synthetic_engine_calibration()[:-1], season=2027)

    def test_engine_targets_must_differ_between_sessions(self):
        rows = synthetic_engine_calibration()
        q = next(r for r in rows if r["gp"] == OFFICIAL_GPS[0] and r["weather"] == "DRY"
                 and r["parameter"] == SESSION_SPECIFIC_PARAMETERS[0] and r["session"] == "QUALIFYING")
        race = next(r for r in rows if r["gp"] == OFFICIAL_GPS[0] and r["weather"] == "DRY"
                    and r["parameter"] == SESSION_SPECIFIC_PARAMETERS[0] and r["session"] == "RACE")
        race["optimal_value"] = q["optimal_value"]
        with self.assertRaisesRegex(SnapshotAdapterError, "distinct"):
            validate_engine_calibration_v244(rows, season=2027)

    def test_provisional_and_invalid_snapshot_rows_are_rejected(self):
        rows = synthetic_engine_calibration()
        rows[0]["status"] = "PROVISIONAL"
        with self.assertRaisesRegex(SnapshotAdapterError, "Provisional"):
            validate_engine_calibration_v244(rows, season=2027)
        broken = copy.deepcopy(self.snapshots)
        broken["WET"]["circuits"][0]["targets"][0]["optimal_value"] = 101
        with self.assertRaises(SnapshotAdapterError):
            build_shared_target_records_v244(broken, season=2027)

    def test_unknown_weather_or_season_is_rejected(self):
        with self.assertRaises(SnapshotAdapterError):
            build_shared_target_records_v244(self.snapshots, season=2028)
        with self.assertRaises(SnapshotAdapterError):
            calculate_setup_penalty_v244(
                {}, self.snapshots, synthetic_engine_calibration(),
                gp="Monza", season=2027, weather="MIXED", session="RACE",
            )


if __name__ == "__main__":
    unittest.main()
