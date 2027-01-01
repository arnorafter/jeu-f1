"""V422 — fail-closed Imola centreline/turn-localization audit tests."""
import json
import math
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "V422" / "imola_turn_localization_audit_v422.json"
CENTRELINE = ROOT / "V361" / "expanded_missing_circuit_centerlines_v361.json"

class V422ImolaLocalizationAuditTests(unittest.TestCase):
    def test_recorded_length_check_is_reproducible(self):
        source = json.loads(CENTRELINE.read_text(encoding="utf-8"))
        imola = next(row for row in source["tracks"] if row["official_gp"] == "Imola")
        points = imola["points"]
        length = sum(math.hypot(b[0]-a[0], b[1]-a[1]) for a,b in zip(points, points[1:]))
        self.assertEqual(len(points), 84)
        self.assertEqual(points[0], points[-1])
        self.assertAlmostEqual(length, 4907.090535131726, places=6)
        self.assertLess(abs(length - 4909) / 4909, 0.0005)
        self.assertFalse(imola["widths_available"])

    def test_official_turn_count_is_not_claimed_as_localized(self):
        audit = json.loads(AUDIT.read_text(encoding="utf-8"))
        self.assertEqual(audit["official_reference"]["historical_autodromo_2021_turn_count"], 21)
        self.assertEqual(audit["official_reference"]["current_f1_layout"]["numbered_corners"], 19)
        self.assertEqual(audit["measured_from_v361_polyline"]["adjacent_triplet_turn_sign_runs"], 17)
        self.assertEqual(audit["conclusion"], "LENGTH_SANITY_PASS_ONLY_CURRENT_F1_CORNER_LOCALIZATION_NOT_CERTIFIED")
        self.assertFalse(audit["measured_from_v361_polyline"]["widths_available"])

    def test_no_edge_or_duel_certification_is_inferred(self):
        audit = json.loads(AUDIT.read_text(encoding="utf-8"))
        joined = " ".join(audit["limits"]).lower()
        self.assertIn("no local track edges", joined)
        self.assertIn("production duel certification", joined)

if __name__ == "__main__":
    unittest.main(verbosity=2)
