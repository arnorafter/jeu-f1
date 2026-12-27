import unittest
from V129.f1_source_evidence_audit_v129 import build_source_evidence_audit_v129


class V129SourceEvidenceAuditTests(unittest.TestCase):
    def test_real_sources_and_chrono_prototype_are_reported(self):
        report=build_source_evidence_audit_v129()
        self.assertEqual(report["audit_version"],"V129")
        self.assertEqual(report["source_year"],2024)
        self.assertEqual(report["historical_reference"]["game_gp_count"],18)
        self.assertEqual(report["historical_reference"]["matched_gp_count"],16)
        self.assertEqual(set(report["historical_reference"]["unmatched_gps"]),{"Hockenheim","Nürburgring"})
        self.assertEqual(report["car_potential"]["cell_count"],108)
        self.assertEqual(len(report["grand_prix"]),18)
        self.assertEqual(report["base_chrono"]["official_circuit_count"],18)
        self.assertEqual(report["base_chrono"]["integrated_geometry_circuit_count"],18)
        self.assertEqual(report["base_chrono"]["anchored_circuit_count"],16)
        self.assertEqual(report["base_chrono"]["unanchored_circuit_count"],2)
        self.assertEqual(set(report["base_chrono"]["unanchored_circuits"]),{"Hockenheim","Nürburgring"})
        self.assertEqual(report["base_chrono"]["perfect_car_offset_s"],-1.0)
        self.assertFalse(report["production_generation"]["ready"])
        self.assertFalse(report["production_generation"]["generated"])
        self.assertFalse(report["production_generation"]["simulation_started"])

    def test_all_detailed_circuit_portions_are_recognized(self):
        report=build_source_evidence_audit_v129()
        self.assertEqual(report["portion_geometry"]["circuit_count"],18)
        self.assertEqual(report["portion_geometry"]["portion_count"],1350)
        self.assertEqual(report["portion_geometry"]["categories"],["straight","fast","medium","slow"])
        rows={r["gp"]:r for r in report["grand_prix"]}
        self.assertEqual(rows["Abu Dhabi"]["geometry"]["portion_count"],112)
        self.assertEqual(rows["Imola"]["geometry"]["status"],"coarse_geojson")
        self.assertEqual(rows["Hockenheim"]["geometry"]["portion_count"],74)
        self.assertEqual(rows["Nürburgring"]["geometry"]["portion_count"],82)

    def test_base_chrono_is_in_development_not_missing(self):
        report=build_source_evidence_audit_v129()
        rows={r["key"]:r for r in report["categories"]}
        self.assertEqual(rows["circuit_geometry"]["status"],"available")
        self.assertEqual(rows["base_pace"]["status"],"in_development")
        self.assertEqual(set(report["base_chrono"]["unanchored_circuits"]),{"Hockenheim","Nürburgring"})

    def test_other_race_components_are_in_development_or_randomized(self):
        report=build_source_evidence_audit_v129()
        rows={r["key"]:r for r in report["categories"]}
        for key in ("race_distance","fuel","settings","tyre_strategy","pit_loss"):
            self.assertEqual(rows[key]["status"],"in_development")
        for key in ("weather","incident_policy"):
            self.assertEqual(rows[key]["status"],"in_development_randomized")
        self.assertEqual(report["production_generation"]["blocked_categories"],[])
        self.assertIn("incident_policy",report["production_generation"]["development_categories"])

    def test_historical_measurements_remain_reference_only(self):
        report=build_source_evidence_audit_v129()
        rows={r["key"]:r for r in report["categories"]}
        self.assertEqual(rows["historical_pace_reference"]["status"],"reference_only")
        self.assertEqual(report["usage_policy"],"historical_reference_only_no_game_input_generation")

    def test_missing_2024_gp_is_not_given_fabricated_race_measurements(self):
        report=build_source_evidence_audit_v129()
        missing={r["gp"]:r for r in report["grand_prix"]}
        for gp in ("Hockenheim","Nürburgring"):
            self.assertEqual(missing[gp]["historical_reference"]["status"],"no_2024_historical_reference")
            self.assertIsNone(missing[gp]["historical_reference"]["median_lap_s"])
            self.assertEqual(missing[gp]["historical_reference"]["valid_lap_observations"],0)


if __name__=="__main__":
    unittest.main()
