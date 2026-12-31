import unittest
from dataclasses import dataclass
from types import SimpleNamespace
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V304.driver_chronometric_v2_v304 import DRIVER_SCORES_V2
from V318.driver_chronometry_frozen_v318 import calculate_driver_gp_delta_v318
from V319.frozen_driver_grid_bridge_v319 import apply_frozen_driver_chronometry_to_grid_v319

@dataclass(frozen=True)
class Car:
    profile: object
    base_lap_time_s: float
    circuit_affinity_delta_s_per_lap: float = 0.0

class TestFrozenDriverGridBridgeV319(unittest.TestCase):
    def setUp(self):
        self.cars=tuple(Car(SimpleNamespace(driver=d),90.0) for d in DRIVER_SCORES_V2)
    def test_applies_v318_to_all_18_cars(self):
        cars,report=apply_frozen_driver_chronometry_to_grid_v319(self.cars,OFFICIAL_GPS[0])
        self.assertEqual(len(cars),18)
        self.assertEqual(report["calibration_version"],"V318")
        self.assertTrue(report["chronometry_applied_once_to_base_lap_time"])
        self.assertTrue(report["affinity_applied_once_by_v91_three_equal_lap_thirds"])
        for c in cars:
            d=c.profile.driver
            calc=calculate_driver_gp_delta_v318(d,OFFICIAL_GPS[0])
            self.assertAlmostEqual(c.base_lap_time_s,90.0+calc["chrono_delta_s_per_lap"],places=12)
            self.assertAlmostEqual(c.circuit_affinity_delta_s_per_lap,-calc["affinity_delta_s_per_lap"],places=12)
    def test_rejects_incomplete_grid(self):
        with self.assertRaises(ValueError):
            apply_frozen_driver_chronometry_to_grid_v319(self.cars[:17],OFFICIAL_GPS[0])
if __name__=="__main__": unittest.main()
