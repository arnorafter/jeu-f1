import unittest

from V140.f1_qualifying_telemetry_inventory_v140 import build_qualifying_telemetry_inventory_v140


class V140QualifyingTelemetryInventoryTests(unittest.TestCase):
    def test_inventory_has_thirteen_circuits_and_seventy_eight_selected_laps(self):
        report = build_qualifying_telemetry_inventory_v140()
        self.assertEqual(report["audit_version"], "V140")
        self.assertEqual(report["circuit_count"], 13)
        self.assertEqual(report["selected_lap_count"], 78)
        self.assertEqual(report["valid_dry_lap_count"], 2124)
        self.assertEqual(report["excluded_wet_lap_count"], 246)

    def test_every_selected_lap_has_six_distinct_drivers_and_dense_samples(self):
        report = build_qualifying_telemetry_inventory_v140()
        for circuit in report["circuits"]:
            laps = circuit["selected_laps"]
            self.assertEqual(len(laps), 6, circuit["circuit"])
            self.assertEqual(len({lap["driver_number"] for lap in laps}), 6)
            self.assertTrue(all(lap["location_samples"] >= 200 for lap in laps))
            self.assertTrue(all(lap["car_data_samples"] >= 200 for lap in laps))

    def test_miami_alias_is_not_mistaken_for_austin_cota(self):
        report = build_qualifying_telemetry_inventory_v140()
        alias = report["archive_alias_excluded"]
        self.assertIn("Miami", alias["actual_session"])
        cota = next(row for row in report["circuits"] if row["circuit"] == "États-Unis (COTA)")
        self.assertEqual(cota["selected_laps"][0]["lap_s"], 92.330)
        self.assertEqual(cota["geometry_status"], "pilot_accepted")

    def test_wet_brazil_is_flagged_and_geometry_limits_remain_explicit(self):
        report = build_qualifying_telemetry_inventory_v140()
        rows = {row["circuit"]: row for row in report["circuits"]}
        self.assertEqual(rows["Brésil"]["excluded_wet_laps"], 204)
        self.assertEqual(rows["Brésil"]["valid_dry_laps"], 45)
        self.assertEqual(rows["Abu Dhabi"]["geometry_status"], "rejected_geometry")
        self.assertEqual(rows["Imola"]["geometry_status"], "no_tumftm_geometry")
        self.assertEqual(rows["Zandvoort"]["geometry_status"], "geometry_warning")

    def test_archive_fingerprints_and_non_production_guardrail_are_present(self):
        report = build_qualifying_telemetry_inventory_v140()
        self.assertEqual(len(report["source_archives"]), 2)
        self.assertEqual(len(report["source_archives"][0]["sha256"]), 64)
        self.assertIn("not a GPS-to-portion speed calibration", report["interpretation"]["not_yet_calibrated"])
        self.assertIn("No V132", report["interpretation"]["production"])


if __name__ == "__main__":
    unittest.main()
