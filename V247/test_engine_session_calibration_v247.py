from __future__ import annotations

import json
import unittest
from pathlib import Path

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V242.session_specific_setup_optima_v242 import SESSION_SPECIFIC_PARAMETERS
from V244.setup_optima_snapshot_adapter_v244 import (
    ENGINE_CALIBRATION_VERSION,
    load_seed_snapshots_v244,
    validate_engine_calibration_v244,
)

ROOT = Path(__file__).resolve().parents[1]
CALIBRATION = ROOT / "V251" / "engine_session_targets_2027.json"
WEATHERS = ("DRY", "WET", "SOAKED")


class EngineSessionCalibrationV247Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = json.loads(CALIBRATION.read_text(encoding="utf-8"))
        cls.snapshots = load_seed_snapshots_v244(ROOT)
        cls.records = validate_engine_calibration_v244(
            cls.payload["records"], season=2027
        )

    def test_exactly_216_approved_unique_engine_targets(self):
        self.assertEqual(self.payload["version"], ENGINE_CALIBRATION_VERSION)
        self.assertEqual(len(self.records), 18 * 3 * 2 * 2)
        keys = {
            (r["gp"], r["weather"], r["parameter"], r["session"])
            for r in self.records
        }
        self.assertEqual(len(keys), 216)
        self.assertEqual({r["gp"] for r in self.records}, set(OFFICIAL_GPS))
        self.assertEqual({r["weather"] for r in self.records}, set(WEATHERS))
        self.assertEqual({r["parameter"] for r in self.records}, set(SESSION_SPECIFIC_PARAMETERS))
        self.assertTrue(all(r["status"] == "APPROVED" for r in self.records))

    def test_seven_point_session_rule_matches_immutable_source_snapshots(self):
        by_key = {
            (r["gp"], r["weather"], r["parameter"], r["session"]): r["optimal_value"]
            for r in self.records
        }
        for weather, snapshot in self.snapshots.items():
            for circuit in snapshot["circuits"]:
                gp = circuit["gp"]
                source = {r["parameter"]: r["optimal_value"] for r in circuit["targets"]}
                self.assertEqual(
                    by_key[(gp, weather, "engine_race_mode", "RACE")],
                    source["engine_race_mode"],
                )
                self.assertEqual(
                    by_key[(gp, weather, "engine_race_mode", "QUALIFYING")],
                    source["engine_race_mode"] - 7,
                )
                self.assertEqual(
                    by_key[(gp, weather, "engine_qualifying_mode", "QUALIFYING")],
                    source["engine_qualifying_mode"],
                )
                self.assertEqual(
                    by_key[(gp, weather, "engine_qualifying_mode", "RACE")],
                    source["engine_qualifying_mode"] - 7,
                )

    def test_all_targets_are_in_range_and_sessions_differ_by_seven(self):
        for value in self.records:
            self.assertGreaterEqual(value["optimal_value"], 0)
            self.assertLessEqual(value["optimal_value"], 100)
        by_key = {
            (r["gp"], r["weather"], r["parameter"], r["session"]): r["optimal_value"]
            for r in self.records
        }
        for gp in OFFICIAL_GPS:
            for weather in WEATHERS:
                for parameter in SESSION_SPECIFIC_PARAMETERS:
                    q = by_key[(gp, weather, parameter, "QUALIFYING")]
                    race = by_key[(gp, weather, parameter, "RACE")]
                    self.assertEqual(abs(q - race), 7)

    def test_source_snapshots_are_not_modified_or_replaced(self):
        self.assertEqual(
            set(self.payload["source_snapshots"]),
            set(WEATHERS),
        )
        self.assertEqual(
            self.payload["calibration_rule"],
            "For each GP and weather: engine_race_mode retains its V248/V249/V250 target in RACE and is 7 points lower in QUALIFYING; engine_qualifying_mode retains its source target in QUALIFYING and is 7 points lower in RACE.",
        )


if __name__ == "__main__":
    unittest.main()
