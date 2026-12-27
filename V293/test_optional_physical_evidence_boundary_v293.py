import unittest

from V293.optional_physical_evidence_boundary_v293 import (
    audit_optional_physical_evidence_boundary_v293,
)


class OptionalPhysicalEvidenceBoundaryV293Tests(unittest.TestCase):
    def test_playable_race_and_season_paths_do_not_import_physical_intake(self):
        report = audit_optional_physical_evidence_boundary_v293()
        self.assertFalse(report["physical_evidence_is_launch_prerequisite"])
        self.assertEqual(report["approved_static_vehicle_source"], "V120")
        self.assertEqual(report["race_runtime"], "V101")
        self.assertEqual(report["season_plan_runtime"], "V117")
        self.assertEqual(report["season_launcher_runtime"], "V276")
        self.assertEqual(len(report["playable_runtime_files"]), 4)

    def test_all_playable_runtime_files_are_checked(self):
        report = audit_optional_physical_evidence_boundary_v293()
        self.assertIn("V261/live_race_session_v261.py", report["imports"])
        self.assertIn("V276/race_fuel_season_launcher_v276.py", report["imports"])


if __name__ == "__main__":
    unittest.main()
