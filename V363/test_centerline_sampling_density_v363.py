import unittest
from centerline_sampling_density_v363 import audit_sampling_density_v363

class SamplingDensityTests(unittest.TestCase):
    def test_dense_line_passes(self):
        points=[[float(i),0.0] for i in range(101)]
        r=audit_sampling_density_v363([{"official_gp":"Dense","points":points}])[0]
        self.assertEqual(r["sampling_status"],"DENSITY_OK")
        self.assertEqual(r["segment_p95_m"],1.0)

    def test_sparse_line_requires_review(self):
        points=[[0.0,0.0],[30.0,0.0],[60.0,0.0],[90.0,0.0]]
        r=audit_sampling_density_v363([{"official_gp":"Sparse","points":points}])[0]
        self.assertEqual(r["sampling_status"],"REVIEW_REQUIRED")
        self.assertIn("P95_SEGMENT_TOO_LONG",r["flags"])

    def test_maximum_segment_guard(self):
        points=[[0.0,0.0],[10.0,0.0],[70.0,0.0]]
        r=audit_sampling_density_v363([{"official_gp":"Long","points":points}])[0]
        self.assertIn("MAX_SEGMENT_TOO_LONG",r["flags"])

    def test_duplicate_gp_rejected(self):
        t={"official_gp":"X","points":[[0,0],[1,0],[1,1]]}
        with self.assertRaises(ValueError): audit_sampling_density_v363([t,t])

    def test_non_finite_rejected(self):
        with self.assertRaises(ValueError):
            audit_sampling_density_v363([{"official_gp":"X","points":[[0,0],[1,float("nan")],[2,0]]}])

    def test_zero_length_rejected(self):
        with self.assertRaises(ValueError):
            audit_sampling_density_v363([{"official_gp":"X","points":[[0,0],[0,0],[1,1]]}])

if __name__ == "__main__":
    unittest.main()
