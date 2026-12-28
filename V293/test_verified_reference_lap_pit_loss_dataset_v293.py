import unittest

from V293.verified_reference_lap_pit_loss_dataset_v293 import (
    load_reference_lap_pit_loss_2025_v293,
    get_reference_lap_candidate_v293,
)


class VerifiedReferenceLapPitLossV293Tests(unittest.TestCase):
    def test_pinned_16_round_dataset_is_candidate_only(self):
        payload = load_reference_lap_pit_loss_2025_v293()
        self.assertEqual(len(payload["records"]), 16)
        self.assertFalse(payload["approved_for_v91"])
        self.assertEqual(payload["collection_run_id"], 52346756146)
        self.assertEqual(payload["artifact_id"], 18072221423)

    def test_historical_german_rounds_are_not_fabricated(self):
        self.assertIsNone(get_reference_lap_candidate_v293("Hockenheim"))
        self.assertIsNone(get_reference_lap_candidate_v293("Nürburgring"))

    def test_small_sample_is_flagged(self):
        row = get_reference_lap_candidate_v293("Australia")
        self.assertEqual(row["status"], "low_sample_candidate")
        self.assertEqual(row["counted_green_stop_count"], 6)
        self.assertGreater(row["median_pit_lane_loss_excluding_stationary_s"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
