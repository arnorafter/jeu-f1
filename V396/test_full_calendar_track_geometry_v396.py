"""V396 full-calendar geometry reconciliation and fail-closed tests."""
import unittest

from V396.full_calendar_track_geometry_v396 import (
    OFFICIAL_GPS_V396, audit_full_calendar_track_geometry_v396,
    load_track_geometry_v396,
)


class TestFullCalendarTrackGeometryV396(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = audit_full_calendar_track_geometry_v396()
        cls.by_gp = {row.official_gp: row for row in cls.rows}

    def test_all_18_calendar_circuits_have_source_geometry(self):
        self.assertEqual(tuple(row.official_gp for row in self.rows), OFFICIAL_GPS_V396)
        self.assertEqual(len(self.rows), 18)

    def test_17_width_profiles_match_their_source_centerlines(self):
        rows = [row for row in self.rows if row.widths_available]
        self.assertEqual(len(rows), 17)
        self.assertTrue(all(row.width_coordinate_max_error_m == 0 for row in rows))

    def test_all_18_race_directions_are_evidence_verified(self):
        self.assertTrue(all(row.race_direction in {"CLOCKWISE", "ANTI_CLOCKWISE"} for row in self.rows))
        self.assertTrue(all(row.source_order_status == "SOURCE_ORDER_IS_RACE_DIRECTION" for row in self.rows))

    def test_only_austin_and_monza_retain_pilot_acceptance(self):
        accepted = {row.official_gp for row in self.rows if row.geometry_status == "pilot_accepted"}
        self.assertEqual(accepted, {"États-Unis", "Monza"})

    def test_abu_dhabi_and_zandvoort_are_blocked_for_layout_mismatch(self):
        self.assertEqual(self.by_gp["Abu Dhabi"].geometry_status, "rejected_length_mismatch")
        self.assertGreater(abs(self.by_gp["Abu Dhabi"].length_delta_pct), 1.0)
        self.assertEqual(self.by_gp["Zandvoort"].geometry_status, "rejected_length_mismatch")
        self.assertGreater(abs(self.by_gp["Zandvoort"].length_delta_pct), 1.0)
        with self.assertRaisesRegex(ValueError, "refuses mismatched layout"):
            load_track_geometry_v396("Zandvoort", allow_research_candidate=True)

    def test_imola_geometry_is_found_but_widths_are_not_fabricated(self):
        row = self.by_gp["Imola"]
        self.assertEqual(row.geometry_status, "candidate_widths_missing")
        self.assertFalse(row.widths_available)
        with self.assertRaisesRegex(ValueError, "refuses non-pilot geometry"):
            load_track_geometry_v396("Imola")
        loaded = load_track_geometry_v396("Imola", allow_research_candidate=True)
        self.assertTrue(all(p.width_left_m is None and p.width_right_m is None
                            for p in loaded.geometry.points))

    def test_six_additional_circuits_pass_v178_raw_telemetry_gate(self):
        passed = {row.official_gp for row in self.rows
                  if row.geometry_status == "candidate_raw_telemetry_gate_passed"}
        self.assertEqual(passed, {
            "Canada", "Silverstone", "Autriche", "Japon", "Belgique", "Bahreïn",
        })
        for gp in passed:
            row = self.by_gp[gp]
            self.assertLess(row.telemetry_alignment_rmse_m, 10.0)
            self.assertGreaterEqual(row.mean_lap_coverage_pct, 94.0)
            with self.assertRaises(ValueError):
                load_track_geometry_v396(gp)
            self.assertEqual(load_track_geometry_v396(
                gp, allow_research_candidate=True
            ).quality.geometry_status, "candidate_raw_telemetry_gate_passed")

    def test_six_circuits_remain_without_accepted_raw_telemetry(self):
        pending = {row.official_gp for row in self.rows
                   if row.geometry_status == "candidate_not_telemetry_audited"}
        self.assertEqual(pending, {
            "Mexico", "Brazil", "Australia", "Hockenheim", "Nürburgring", "Chine",
        })

    def test_spain_imola_and_abu_dhabi_keep_telemetry_alignment_rejections(self):
        self.assertEqual(self.by_gp["Espagne"].telemetry_alignment_status, "rejected_alignment")
        self.assertEqual(self.by_gp["Espagne"].geometry_status, "candidate_alignment_rejected")
        self.assertEqual(self.by_gp["Imola"].telemetry_alignment_status, "rejected_alignment")
        self.assertEqual(self.by_gp["Abu Dhabi"].telemetry_alignment_status, "rejected_alignment")
        self.assertGreater(self.by_gp["Espagne"].telemetry_alignment_rmse_m, 10.0)
        self.assertGreater(self.by_gp["Imola"].telemetry_alignment_rmse_m, 10.0)

    def test_brazil_session_mismatch_is_not_promoted(self):
        self.assertEqual(self.by_gp["Brazil"].telemetry_alignment_status, "session_mismatch")
        self.assertEqual(self.by_gp["Brazil"].geometry_status, "candidate_not_telemetry_audited")

    def test_austin_and_monza_load_for_pilot(self):
        for gp in ("États-Unis", "Monza"):
            loaded = load_track_geometry_v396(gp)
            self.assertEqual(loaded.quality.geometry_status, "pilot_accepted")
            self.assertTrue(all(p.width_left_m and p.width_right_m
                                for p in loaded.geometry.points))


if __name__ == "__main__":
    unittest.main(verbosity=2)
