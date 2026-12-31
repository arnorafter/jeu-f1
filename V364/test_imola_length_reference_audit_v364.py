import unittest
from imola_length_reference_audit_v364 import audit_centerline_reference_v364

class ImolaLengthReferenceTests(unittest.TestCase):
    def test_reference_length_matches_within_tolerance(self):
        track={"points":[[0,0],[1000,0],[1000,1000],[0,1000],[0,0]]}
        r=audit_centerline_reference_v364(track,4000)
        self.assertEqual(r["length_status"],"WITHIN_REFERENCE_TOLERANCE")
        self.assertEqual(r["polyline_length_m"],4000)

    def test_length_mismatch_is_reviewed(self):
        track={"points":[[0,0],[1000,0],[1000,1000],[0,1000],[0,0]]}
        r=audit_centerline_reference_v364(track,4100)
        self.assertEqual(r["length_status"],"REVIEW_REQUIRED")

    def test_open_line_gets_closing_segment(self):
        track={"points":[[0,0],[1000,0],[1000,1000],[0,1000]]}
        r=audit_centerline_reference_v364(track,4000)
        self.assertFalse(r["explicitly_closed"])
        self.assertEqual(r["segment_count"],4)
        self.assertEqual(r["polyline_length_m"],4000)

    def test_nearest_rank_p95(self):
        track={"points":[[0,0],[1,0],[2,0],[3,0],[4,0],[5,0],[6,0],[7,0],[8,0],[9,0],[10,0],[100,0]]}
        r=audit_centerline_reference_v364(track,200)
        self.assertEqual(r["segment_p95_m"],100)

    def test_invalid_reference_rejected(self):
        with self.assertRaises(ValueError):
            audit_centerline_reference_v364({"points":[[0,0],[1,0],[1,1]]},0)

    def test_non_finite_coordinate_rejected(self):
        with self.assertRaises(ValueError):
            audit_centerline_reference_v364({"points":[[0,0],[float("nan"),1],[1,1]]},2)

if __name__=="__main__":
    unittest.main()
