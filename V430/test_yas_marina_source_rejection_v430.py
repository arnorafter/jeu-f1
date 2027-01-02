"""V430 — reject the pre-2021 TUM Yas Marina profile for current F1 use."""
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "V430" / "yas_marina_source_rejection_v430.json"
V406 = ROOT / "V406" / "three_missing_circuit_source_recovery_v406.json"


class V430YasMarinaSourceRejectionTests(unittest.TestCase):
    def test_tum_profile_is_rejected_against_current_fia_layout(self):
        audit = json.loads(AUDIT.read_text())
        self.assertEqual(audit["decision"], "REJECT_TUM_YASMARINA_AS_CURRENT_F1_TRACK_PROFILE")
        self.assertEqual(audit["official_reference"]["length_m"], 5281)
        self.assertEqual(audit["official_reference"]["turn_count"], 16)
        tum = audit["rejected_tum_source"]
        self.assertAlmostEqual(tum["computed_closed_polyline_length_m"], 5546.569516506401, places=6)
        self.assertGreater(tum["relative_length_error"], 0.05)
        self.assertGreater(tum["best_cyclic_similarity_fit_rms_m"], 20.0)
        self.assertEqual(tum["widths_status"], "DO_NOT_TRANSFER_TO_V406")

    def test_v406_remains_centreline_candidate_without_width_profile(self):
        audit = json.loads(AUDIT.read_text())
        source = json.loads(V406.read_text())
        yas = next(track for track in source["tracks"] if track["official_gp"] == "Abu Dhabi")
        self.assertAlmostEqual(yas["computed_polyline_length_m"], 5292.75, places=2)
        self.assertEqual(yas["width_profile_status"], "REFERENCE_ONLY_NOT_A_STATION_BY_STATION_PROFILE")
        self.assertEqual(audit["width_profile_status"], "UNKNOWN_NO_CURRENT_LAYOUT_LOCAL_LEFT_RIGHT_WIDTHS")
        self.assertNotIn("width_right_m", yas)
        self.assertNotIn("width_left_m", yas)


if __name__ == "__main__":
    unittest.main()
