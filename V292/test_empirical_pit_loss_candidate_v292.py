import unittest

from V292.empirical_pit_loss_candidate_v292 import (
    analyse_pit_stop_v292, _parse_jolpica_time_v292,
)


class EmpiricalPitLossCandidateV292Tests(unittest.TestCase):
    def make_rows(self, inlap=110.0, outlap=108.0, stop=3.0):
        rows = []
        for n, duration in ((7, 100.0), (8, 101.0), (9, 99.0),
                            (10, inlap), (11, outlap), (12, 102.0),
                            (13, 100.0), (14, 101.0)):
            rows.append({
                "driver_number": 44, "lap_number": n,
                "lap_duration": duration,
                "is_pit_out_lap": n == 11,
            })
        return {"driver_number": 44, "lap_number": 10,
                "stop_duration": stop, "lane_duration": 23.0}, rows

    def test_subtracts_stationary_time_from_paired_lap_excess(self):
        pit, laps = self.make_rows()
        result = analyse_pit_stop_v292(pit, laps)
        self.assertIsNotNone(result)
        self.assertEqual(result["pre_baseline_s"], 100.0)
        self.assertEqual(result["post_baseline_s"], 101.0)
        self.assertEqual(result["paired_excess_including_stationary_s"], 17.0)
        self.assertEqual(result["net_pit_loss_candidate_s"], 14.0)
        self.assertIsNone(result["gross_excess_only_s"])

    def test_missing_stationary_time_is_gross_only_not_net_candidate(self):
        pit, laps = self.make_rows(stop=None)
        result = analyse_pit_stop_v292(pit, laps)
        self.assertIsNotNone(result)
        self.assertIsNone(result["net_pit_loss_candidate_s"])
        self.assertEqual(result["gross_excess_only_s"], 17.0)

    def test_jolpica_lap_time_parser(self):
        self.assertEqual(_parse_jolpica_time_v292("1:32.456"), 92.456)
        self.assertEqual(_parse_jolpica_time_v292("88.2"), 88.2)
        self.assertIsNone(_parse_jolpica_time_v292("not-a-time"))

    def test_neutralized_window_is_rejected(self):
        pit, laps = self.make_rows()
        self.assertIsNone(analyse_pit_stop_v292(pit, laps, {8, 9, 10}))

    def test_rejects_missing_outlap_flag_or_baselines(self):
        pit, laps = self.make_rows()
        laps = [dict(row, is_pit_out_lap=False) if row["lap_number"] == 11 else row for row in laps]
        self.assertIsNone(analyse_pit_stop_v292(pit, laps))
        pit, laps = self.make_rows()
        laps = [row for row in laps if row["lap_number"] not in (7, 8, 12, 13)]
        self.assertIsNone(analyse_pit_stop_v292(pit, laps))


if __name__ == "__main__":
    unittest.main(verbosity=2)
