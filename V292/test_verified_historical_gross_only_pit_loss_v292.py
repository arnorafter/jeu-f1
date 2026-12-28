import unittest

from V292.verified_historical_gross_only_pit_loss_v292 import (
    load_historical_gross_only_pit_loss_v292,
    get_historical_gross_only_pit_loss_v292,
)


class HistoricalGrossOnlyPitLossV292Tests(unittest.TestCase):
    def test_both_german_rounds_have_pinned_gross_evidence_only(self):
        payload = load_historical_gross_only_pit_loss_v292()
        self.assertEqual(len(payload["records"]), 2)
        self.assertFalse(payload["approved_for_v91"])
        for gp in ("Hockenheim", "Nürburgring"):
            row = get_historical_gross_only_pit_loss_v292(gp)
            self.assertIsNotNone(row)
            self.assertGreater(row["median_gross_excess_including_stationary_s"], 0)
            self.assertGreater(row["official_median_total_pit_passage_s"], 0)
            self.assertEqual(row["status"], "gross_only_historical_no_stationary")

    def test_no_net_pit_loss_is_fabricated(self):
        for gp in ("Hockenheim", "Nürburgring"):
            row = get_historical_gross_only_pit_loss_v292(gp)
            self.assertNotIn("pit_lane_loss_s", row)
            self.assertNotIn("net_pit_loss_candidate_s", row)


if __name__ == "__main__":
    unittest.main(verbosity=2)
