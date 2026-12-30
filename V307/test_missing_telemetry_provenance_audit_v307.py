import copy
import json
import unittest
from V307.missing_telemetry_provenance_audit_v307 import EVIDENCE_PATH, audit_missing_telemetry_provenance_v307

class MissingTelemetryProvenanceV307Tests(unittest.TestCase):
    def test_exact_seven_missing_circuits_have_source_backed_reasons(self):
        report = audit_missing_telemetry_provenance_v307()
        self.assertTrue(report["missing_circuit_provenance_complete"])
        self.assertEqual(report["v174_exposure_circuits"], 11)
        self.assertEqual(report["v174_missing_circuits"], 7)
        self.assertEqual(report["missing_by_status"]["raw_car_data_missing"], ["Australia", "Chine", "Mexico", "Zandvoort"])
        self.assertEqual(report["missing_by_status"]["excluded_session_mismatch"], ["Brazil"])
        self.assertEqual(report["missing_by_status"]["no_continuous_telemetry"], ["Hockenheim", "Nürburgring"])

    def test_v178_seven_circuit_sample_does_not_add_coverage(self):
        report = audit_missing_telemetry_provenance_v307()
        self.assertEqual(report["v178_validated_laps"], 42)
        self.assertEqual(len(report["v178_validated_circuits"]), 7)
        self.assertFalse(report["v178_adds_new_v174_circuit_coverage"])
        self.assertFalse(report["geometry_can_replace_telemetry"])
        self.assertFalse(report["missing_exposure_imputed"])
        self.assertFalse(report["chrono_seconds_calculated"])
        self.assertFalse(report["production_coefficients_changed"])

    def test_tampered_source_reason_is_rejected(self):
        evidence = json.loads(EVIDENCE_PATH.read_text(encoding="utf-8"))
        evidence = copy.deepcopy(evidence)
        evidence["missing_game_gps"]["Brazil"]["reason"] = "invented"
        with self.assertRaises(ValueError):
            audit_missing_telemetry_provenance_v307(evidence)

if __name__ == "__main__":
    unittest.main()
