import unittest

from V129.f1_source_evidence_audit_v129 import build_source_evidence_audit_v129


class V129SourceEvidenceAuditTests(unittest.TestCase):
    def test_real_repository_sources_are_reported_without_becoming_game_defaults(self):
        report = build_source_evidence_audit_v129()
        self.assertEqual(report["audit_version"], "V129")
        self.assertEqual(report["historical_reference"]["source_year"], 2024)
        self.assertEqual(report["historical_reference"]["game_gp_count"], 18)
        self.assertEqual(report["historical_reference"]["matched_gp_count"], 16)
        self.assertEqual(set(report["historical_reference"]["unmatched_gps"]), {"Hockenheim", "Nürburgring"})
        self.assertEqual(report["car_potential"]["cell_count"], 108)
        self.assertEqual(len(report["grand_prix"]), 18)
        self.assertFalse(report["production_generation"]["ready"])
        self.assertFalse(report["production_generation"]["generated"])
        self.assertFalse(report["production_generation"]["simulation_started"])

    def test_reference_only_sources_are_never_listed_as_available_game_inputs(self):
        report = build_source_evidence_audit_v129()
        rows = {item["key"]: item for item in report["categories"]}
        self.assertEqual(rows["historical_pace_reference"]["status"], "reference_only")
        self.assertEqual(rows["pit_loss"]["status"], "reference_only")
        self.assertEqual(rows["weather"]["status"], "reference_only")
        self.assertEqual(rows["base_pace"]["status"], "missing")
        self.assertEqual(rows["race_distance"]["status"], "missing")
        self.assertEqual(rows["fuel"]["status"], "missing")
        self.assertEqual(rows["settings"]["status"], "missing")
        self.assertEqual(rows["incident_policy"]["status"], "missing")
        self.assertEqual(report["usage_policy"], "historical_reference_only_no_game_input_generation")

    def test_missing_historical_gp_remains_without_fabricated_measurements(self):
        report = build_source_evidence_audit_v129()
        missing = {row["gp"]: row for row in report["grand_prix"]}
        for gp in ("Hockenheim", "Nürburgring"):
            self.assertEqual(missing[gp]["historical_reference"]["status"], "no_2024_historical_reference")
            self.assertIsNone(missing[gp]["historical_reference"]["median_lap_s"])
            self.assertEqual(missing[gp]["historical_reference"]["valid_lap_observations"], 0)


if __name__ == "__main__":
    unittest.main()
