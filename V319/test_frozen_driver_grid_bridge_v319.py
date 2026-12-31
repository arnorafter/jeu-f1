import unittest
from dataclasses import dataclass
from types import SimpleNamespace
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V304.driver_chronometric_v2_v304 import DRIVER_SCORES_V2
from V318.driver_chronometry_frozen_v318 import DRIVER_SCORES_V318
from V319.frozen_driver_grid_bridge_v319 import apply_frozen_driver_chronometry_to_grid_v319

@dataclass(frozen=True)
class Car:
    profile: object
    base_lap_time_s: float

class TestFrozenDriverGridBridgeV319(unittest.TestCase):
    def setUp(self):
        self.cars=tuple(Car(SimpleNamespace(driver=d),90.0) for d in DRIVER_SCORES_V2)
    def test_applies_v318_to_all_18_cars(self):
        cars,report=apply_frozen_driver_chronometry_to_grid_v319(self.cars,OFFICIAL_GPS[0])
        self.assertEqual(len(cars),18)
        self.assertEqual(report["calibration_version"],"V318")
        self.assertTrue(report["applied_once_to_base_lap_time"])
        self.assertTrue(report["affinity_included"])
        for c in cars:
            self.assertNotEqual(c.base_lap_time_s,90.0)
    def test_rejects_incomplete_grid(self):
        with self.assertRaises(ValueError):
            apply_frozen_driver_chronometry_to_grid_v319(self.cars[:17],OFFICIAL_GPS[0])
if __name__=="__main__": unittest.main()
