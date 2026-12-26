from dataclasses import asdict
import unittest

from f1_race_physics_v40 import PhysicsConfig


class RuntimeContractV267Tests(unittest.TestCase):
    def test_pinned_v40_exposes_fuel_burn_and_mass_effect_but_not_tank_capacity(self):
        values = asdict(PhysicsConfig())
        self.assertIn("fuel_burn_kg_per_km", values)
        self.assertIn("fuel_mass_time_s_per_kg_lap", values)
        self.assertNotIn("tank_capacity_kg", values)
        self.assertGreater(values["fuel_burn_kg_per_km"], 0)
        self.assertGreater(values["fuel_mass_time_s_per_kg_lap"], 0)


if __name__ == "__main__":
    unittest.main()
