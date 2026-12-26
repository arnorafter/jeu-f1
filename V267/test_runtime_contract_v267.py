from dataclasses import asdict
import unittest

from f1_race_physics_v40 import PhysicsConfig

class RuntimeContractV267Tests(unittest.TestCase):
    def test_print_physics_configuration_fields_for_fuel_contract(self):
        config = PhysicsConfig()
        payload = asdict(config)
        print("V267_PHYSICS_CONFIG_FIELDS", sorted(payload))
        print("V267_PHYSICS_FUEL_FIELDS", {
            key: value for key, value in payload.items()
            if "fuel" in key.lower() or "tank" in key.lower() or "capacity" in key.lower()
        })
        self.assertTrue(payload)
