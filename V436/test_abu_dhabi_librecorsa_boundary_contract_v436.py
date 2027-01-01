"""V436 — fail-closed contract tests for the licensed Yas Marina boundary payload.

The live LibreCorsa track_data.json was not retrieved in this run. These tests validate
only the documented payload contract and reject incomplete/misaligned synthetic inputs;
they do not certify Abu Dhabi road edges or widths.
"""
import json
import math
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "V436" / "abu_dhabi_librecorsa_boundary_contract_v436.json"


def validate_track_data(payload):
    metadata = payload.get("metadata") or {}
    boundaries = payload.get("boundaries") or {}
    samples = payload.get("samples") or []
    required_meta = ("lengthMeters", "sampleSpacingM", "modelOffset")
    if any(key not in metadata for key in required_meta):
        raise ValueError("missing track-frame metadata")
    if not samples or len(samples) < 3:
        raise ValueError("insufficient centreline samples")
    if not isinstance(boundaries.get("spacingM"), (int, float)) or boundaries["spacingM"] <= 0:
        raise ValueError("invalid boundary spacing")
    left, right = boundaries.get("left"), boundaries.get("right")
    if not isinstance(left, list) or not isinstance(right, list) or len(left) != len(right):
        raise ValueError("left/right road boundaries must be paired")
    if len(left) < 3:
        raise ValueError("insufficient paired road boundary points")
    for side in (left, right):
        for point in side:
            if not isinstance(point, list) or len(point) != 3:
                raise ValueError("boundary point must be a 3D local-track coordinate")
            if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in point):
                raise ValueError("non-finite boundary coordinate")
    # Wall lines are deliberately not used to calculate road width.
    widths = [math.dist(a, b) for a, b in zip(left, right)]
    if any(width <= 0 for width in widths):
        raise ValueError("crossed or coincident left/right road edges")
    return widths


class V436AbuDhabiLibreCorsaBoundaryContractTests(unittest.TestCase):
    def test_pinned_source_contract_is_explicit_and_fail_closed(self):
        audit = json.loads(AUDIT.read_text(encoding="utf-8"))
        self.assertEqual(audit["version"], "V436")
        self.assertEqual(audit["source"]["track_id"], "yas_marina_gp")
        self.assertEqual(audit["source"]["credit"]["license"], "CC BY-SA 4.0")
        self.assertFalse(audit["current_status"]["live_payload_obtained"])
        self.assertEqual(audit["current_status"]["local_left_right_width_profile"],
                         "APPROXIMATE_SYNTHETIC_PROFILE_TO_BE_USED_FOR_DUEL_QA_ONLY")
        self.assertIn("wall_left", audit["schema"]["boundaries"])
        self.assertIn("wall_right", audit["schema"]["boundaries"])

    def test_valid_synthetic_paired_edges_return_local_chord_widths(self):
        payload = {
            "metadata": {"lengthMeters": 5280.8, "sampleSpacingM": 1.0, "modelOffset": [0, 0, 0]},
            "samples": [{"p": [0, 0, 0]}, {"p": [1, 0, 0]}, {"p": [2, 0, 0]}],
            "boundaries": {
                "spacingM": 1.0,
                "left": [[0, 0, -6], [1, 0, -7], [2, 0, -8]],
                "right": [[0, 0, 6], [1, 0, 7], [2, 0, 8]],
                "wallLeft": [[0, 0, -12], [1, 0, -12], [2, 0, -12]],
                "wallRight": [[0, 0, 12], [1, 0, 12], [2, 0, 12]],
            },
        }
        self.assertEqual(validate_track_data(payload), [12.0, 14.0, 16.0])

    def test_missing_or_unpaired_edges_are_rejected(self):
        base = {
            "metadata": {"lengthMeters": 5280.8, "sampleSpacingM": 1.0, "modelOffset": [0, 0, 0]},
            "samples": [{"p": [0, 0, 0]}, {"p": [1, 0, 0]}, {"p": [2, 0, 0]}],
            "boundaries": {"spacingM": 1.0, "left": [[0, 0, -6]] * 3, "right": [[0, 0, 6]] * 2},
        }
        with self.assertRaisesRegex(ValueError, "paired"):
            validate_track_data(base)
        del base["boundaries"]["left"]
        with self.assertRaisesRegex(ValueError, "paired"):
            validate_track_data(base)

    def test_wall_distances_cannot_substitute_for_road_edges(self):
        payload = {
            "metadata": {"lengthMeters": 5280.8, "sampleSpacingM": 1.0, "modelOffset": [0, 0, 0]},
            "samples": [{"p": [0, 0, 0]}, {"p": [1, 0, 0]}, {"p": [2, 0, 0]}],
            "boundaries": {
                "spacingM": 1.0,
                "left": [[0, 0, -6], [1, 0, -6], [2, 0, -6]],
                "right": [[0, 0, 6], [1, 0, 6], [2, 0, 6]],
                "wallLeft": [[0, 0, -20], [1, 0, -20], [2, 0, -20]],
                "wallRight": [[0, 0, 20], [1, 0, 20], [2, 0, 20]],
            },
        }
        self.assertEqual(validate_track_data(payload), [12.0, 12.0, 12.0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
