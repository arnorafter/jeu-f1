import unittest
from unittest.mock import patch

from V291.openf1_pit_lane_transit_v291 import fetch_openf1_pit_lane_transit_v291, load_fia_historical_pit_duration_v291
from V291.verified_pit_lane_transit_dataset_v291 import load_pit_lane_transit_reference_v291


class OpenF1PitLaneTransitV291Tests(unittest.TestCase):
    def test_computes_transit_component_without_binding_engine_loss(self):
        rows = [
            {"lane_duration": 23.0, "stop_duration": 2.0},
            {"lane_duration": 24.0, "stop_duration": 3.0},
            {"lane_duration": 25.0, "stop_duration": 4.0},
            {"lane_duration": 22.0, "stop_duration": None},
        ]
        with patch("V291.openf1_pit_lane_transit_v291._openf1_race_session_v290",
                   return_value={"session_key": 9662}) as session, \
             patch("V291.openf1_pit_lane_transit_v291._openf1_get_json_v290",
                   return_value=rows) as fetch:
            result = fetch_openf1_pit_lane_transit_v291("Monza")
        self.assertEqual(result["pit_lane_transit_s"], 21.0)
        self.assertEqual(result["pit_lane_total_duration_s"], 24.0)
        self.assertEqual(result["pit_stop_stationary_s"], 3.0)
        self.assertEqual(result["sample_count"], 3)
        self.assertEqual(result["session"], "R")
        self.assertEqual(result["semantics"],
            "pit_lane_transit_excluding_stationary_time_not_net_loss_vs_on_track")
        self.assertNotIn("pit_lane_loss_s", result)
        session.assert_called_once()
        fetch.assert_called_once()

    def test_rejects_pre_2024_german_references_without_fabrication(self):
        for gp, year in (("Hockenheim", 2019), ("Nürburgring", 2020)):
            with self.subTest(gp=gp):
                with self.assertRaisesRegex(ValueError, "coverage starts at the 2024"):
                    fetch_openf1_pit_lane_transit_v291(gp)

    def test_fia_german_reports_provide_total_passage_only(self):
        hockenheim = load_fia_historical_pit_duration_v291("Hockenheim")
        eifel = load_fia_historical_pit_duration_v291("Nürburgring")
        self.assertEqual(hockenheim["pit_lane_total_duration_s"], 21.106)
        self.assertEqual(hockenheim["sample_count"], 73)
        self.assertIsNone(hockenheim["pit_lane_transit_s"])
        self.assertIsNone(hockenheim["pit_stop_stationary_s"])
        self.assertEqual(eifel["pit_lane_total_duration_s"], 22.700)
        self.assertEqual(eifel["sample_count"], 33)
        self.assertIsNone(eifel["pit_lane_transit_s"])
        self.assertNotIn("pit_lane_loss_s", eifel)

    def test_rejects_missing_or_invalid_stop_duration(self):
        rows = [
            {"lane_duration": 23.0},
            {"lane_duration": 22.0, "stop_duration": None},
            {"lane_duration": 2.0, "stop_duration": 3.0},
            {"lane_duration": float("nan"), "stop_duration": 2.0},
        ]
        with patch("V291.openf1_pit_lane_transit_v291._openf1_race_session_v290",
                   return_value={"session_key": 9662}), \
             patch("V291.openf1_pit_lane_transit_v291._openf1_get_json_v290",
                   return_value=rows):
            with self.assertRaisesRegex(ValueError, "no valid paired"):
                fetch_openf1_pit_lane_transit_v291("Monza")

    def test_versioned_reference_keeps_16_transit_values_and_two_historical_gaps(self):
        records = load_pit_lane_transit_reference_v291()
        self.assertEqual(len(records), 18)
        self.assertEqual(sum(row["status"] == "transit_available" for row in records.values()), 16)
        self.assertEqual(sum(row["status"] == "total_only" for row in records.values()), 2)
        self.assertEqual(records["Hockenheim"]["status"], "total_only")
        self.assertEqual(records["Hockenheim"]["pit_lane_total_duration_s"], 21.106)
        self.assertIsNone(records["Hockenheim"]["pit_lane_transit_s"])
        self.assertEqual(records["Nürburgring"]["pit_lane_total_duration_s"], 22.700)
        self.assertEqual(records["Monza"]["pit_lane_transit_s"], 22.197)
        self.assertEqual(records["Monza"]["pit_lane_total_duration_s"], 26.394)
        self.assertNotIn("pit_lane_loss_s", records["Monza"])

    def test_rejects_unknown_gp(self):
        with self.assertRaisesRegex(ValueError, "unknown GP"):
            fetch_openf1_pit_lane_transit_v291("Monaco")


if __name__ == "__main__":
    unittest.main(verbosity=2)
