"""Regression check for the frozen physics source archive used by V91/V101."""
from importlib import import_module
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "F1_Race_Physics_V57_research_package.zip"


class LegacyPhysicsArchiveTests(unittest.TestCase):
    def test_archive_is_present(self):
        self.assertTrue(ARCHIVE.is_file(), "The frozen V57 source archive is required")

    def test_original_physics_modules_import_from_archive(self):
        # Importing the actual engine installs the archive path exactly as production does.
        import_module("V101.f1_event_driven_race_engine_v101")
        import_module("V91.f1_integrated_race_engine_v91")
        names = (
            "f1_driver_ai_v51",
            "f1_race_field_v50",
            "f1_race_physics_v40",
            "f1_engine_reliability_v41",
            "f1_integrated_physics_v41",
        )
        for name in names:
            with self.subTest(module=name):
                module = import_module(name)
                self.assertIn("F1_Race_Physics_V57_research_package.zip", module.__file__)



if __name__ == "__main__":
    unittest.main()
