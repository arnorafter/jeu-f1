import csv, gzip, io, tempfile, unittest, zipfile
from V316.raw_telemetry_coverage_v316 import audit_lap, audit_archive, validate_result

def gz(rows):
    buf=io.BytesIO()
    with gzip.GzipFile(fileobj=buf,mode="wb") as stream:
        stream.write(("date,speed,throttle,brake,x,y\\n"+"".join(",".join(map(str,r))+"\\n" for r in rows)).encode())
    return buf.getvalue()

class V316TemporalCoverageTests(unittest.TestCase):
    def test_exact_overlap_no_flags(self):
        car=[{"date":f"2024-01-01T00:00:0{i}Z"} for i in range(4)]
        gps=[{"date":f"2024-01-01T00:00:0{i}Z"} for i in range(4)]
        r=audit_lap(car,gps,"lap/location.csv.gz")
        self.assertEqual(r["car_samples_outside_gps_coverage"],0)
        self.assertEqual(r["car_gps_overlap_pct_of_union"],100.0)
        self.assertFalse(r["requires_review"])

    def test_outside_and_duplicate_samples_detected(self):
        car=[{"date":"2024-01-01T00:00:00Z"},{"date":"2024-01-01T00:00:00Z"},
             {"date":"2024-01-01T00:00:05Z"}]
        gps=[{"date":"2024-01-01T00:00:01Z"},{"date":"2024-01-01T00:00:03Z"}]
        r=audit_lap(car,gps,"lap/location.csv.gz")
        self.assertEqual(r["car_samples_outside_gps_coverage"],2)
        self.assertEqual(r["car_data"]["duplicate_count"],1)
        self.assertTrue(r["requires_review"])

    def test_archive_layout_and_validation(self):
        with tempfile.NamedTemporaryFile(suffix=".zip") as tmp:
            with zipfile.ZipFile(tmp.name,"w") as z:
                base="canada/driver_1/lap_1"
                z.writestr(base+"/location.csv.gz",gz([
                    ["2024-01-01T00:00:00Z",100,50,0,0,0],
                    ["2024-01-01T00:00:01Z",101,60,0,0,0]]))
                z.writestr(base+"/car_data.csv.gz",gz([
                    ["2024-01-01T00:00:00Z",100,50,0,0,0],
                    ["2024-01-01T00:00:01Z",101,60,0,0,0]]))
            result=audit_archive(tmp.name)
            validate_result(result)
            self.assertEqual(result["gps_laps_found"],1)
            self.assertFalse(result["geometry_projection_performed"])

if __name__=="__main__": unittest.main()
