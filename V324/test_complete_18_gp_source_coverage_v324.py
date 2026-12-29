import unittest
from V324.complete_18_gp_source_coverage_v324 import build_v324_matrix, validate_v324_matrix
class V324Tests(unittest.TestCase):
    def test_exact_18_gp_coverage_partition(self):
        s=build_v324_matrix()["summary"]
        self.assertEqual((s["calendar_gp_count"],s["v183_reference_circuits"],s["raw_auxiliary_only_circuits"],s["aggregate_auxiliary_only_circuits"],s["geometry_only_circuits"]),(18,9,4,3,2))
    def test_japan_is_v183_broad_and_nonzero(self):
        r=build_v324_matrix()
        j=next(x for x in r["rows"] if x["gp"]=="Japon")
        self.assertEqual(j["v183_six_feature_distances_m"]["acceleration_out_corner_m"],3833.2)
        self.assertEqual(j["v183_six_feature_distances_m"]["acceleration_relaunch_m"],4438.7)
    def test_auxiliary_raw_metrics_are_not_promoted(self):
        r=build_v324_matrix()
        z=next(x for x in r["rows"] if x["gp"]=="Zandvoort")
        self.assertEqual(z["coverage_status"],"RAW_AUXILIARY_ONLY")
        self.assertIsNone(z["v183_six_feature_distances_m"])
        self.assertIsNotNone(z["raw_telemetry_auxiliary"])
    def test_aggregate_fields_remain_partial(self):
        r=build_v324_matrix()
        b=next(x for x in r["rows"] if x["gp"]=="Bahreïn")
        self.assertEqual(b["coverage_status"],"AGGREGATE_AUXILIARY_ONLY")
        self.assertIsNone(b["aggregate_telemetry_auxiliary"]["Frein actif distance %"])
    def test_two_german_circuits_are_not_fabricated(self):
        r=build_v324_matrix()
        for name in ("Hockenheim","Nürburgring"):
            x=next(x for x in r["rows"] if x["gp"]==name)
            self.assertEqual(x["coverage_status"],"GEOMETRY_ONLY_NO_CONTINUOUS_TELEMETRY")
            self.assertIsNone(x["v183_six_feature_distances_m"])
    def test_governance(self):
        self.assertTrue(validate_v324_matrix())
if __name__ == "__main__": unittest.main()
