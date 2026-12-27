import unittest
from types import SimpleNamespace

from f1_integrated_race_engine_v91 import ENGINE_MODES, _expected_fuel_burn
from f1_race_physics_v40 import PhysicsConfig, Weather
from V116.f1_simplified_engine_inputs_v116 import build_simplified_circuit_profile_v116
from V274.race_fuel_planner_v274 import plan_explicit_race_fuel_v274


def config(laps=70):
    return SimpleNamespace(
        race_laps=laps,
        circuit=build_simplified_circuit_profile_v116("Monza"),
        weather=Weather(),
        physics_config=PhysicsConfig(),
    )


class RaceFuelPlannerV274Tests(unittest.TestCase):
    def test_sums_the_same_per_lap_burn_used_by_v91(self):
        race = config(70)
        modes = {lap: "Normal" for lap in range(1, 71)}
        result = plan_explicit_race_fuel_v274(race, engine_mode_by_lap=modes, reserve_kg=0.0)
        expected = sum(_expected_fuel_burn(race, "Normal") for _ in range(70))
        self.assertAlmostEqual(result["predicted_race_consumption_kg"], expected, places=5)
        self.assertEqual(result["initial_fuel_kg"], result["predicted_race_consumption_kg"])
        self.assertEqual(result["explicit_reserve_kg"], 0.0)
        self.assertEqual(result["reserve_policy"], "caller_supplied_no_automatic_margin")

    def test_reserve_is_explicit_and_added_without_an_invented_margin(self):
        race = config(60)
        modes = {lap: "Economy" if lap <= 20 else "Normal" for lap in range(1, 61)}
        base = plan_explicit_race_fuel_v274(race, engine_mode_by_lap=modes, reserve_kg=0)
        reserve = plan_explicit_race_fuel_v274(race, engine_mode_by_lap=modes, reserve_kg=5.25)
        self.assertAlmostEqual(
            reserve["initial_fuel_kg"] - base["initial_fuel_kg"], 5.25, places=5
        )
        self.assertEqual(reserve["engine_mode_lap_counts"], {"Economy": 20, "Normal": 40})

    def test_engine_mode_changes_use_the_existing_v91_v40_factors(self):
        race = config(10)
        normal = {lap: "Normal" for lap in range(1, 11)}
        performance = {lap: "Performance" for lap in range(1, 11)}
        a = plan_explicit_race_fuel_v274(race, engine_mode_by_lap=normal, reserve_kg=0)
        b = plan_explicit_race_fuel_v274(race, engine_mode_by_lap=performance, reserve_kg=0)
        self.assertAlmostEqual(
            b["predicted_race_consumption_kg"],
            10 * _expected_fuel_burn(race, "Performance"),
            places=5,
        )
        self.assertGreater(b["predicted_race_consumption_kg"], a["predicted_race_consumption_kg"])

    def test_rejects_missing_modes_invalid_laps_and_implicit_reserve(self):
        with self.assertRaisesRegex(ValueError, "cover every race lap"):
            plan_explicit_race_fuel_v274(
                config(5), engine_mode_by_lap={1: "Normal"}, reserve_kg=0
            )
        with self.assertRaisesRegex(ValueError, "race_laps"):
            plan_explicit_race_fuel_v274(
                config(2), engine_mode_by_lap={1: "Normal", 2: "Normal"}, reserve_kg=0
            )
        with self.assertRaisesRegex(ValueError, "reserve_kg"):
            plan_explicit_race_fuel_v274(
                config(3), engine_mode_by_lap={i: "Normal" for i in range(1, 4)},
                reserve_kg=float("nan"),
            )
        with self.assertRaisesRegex(ValueError, "engine mode"):
            plan_explicit_race_fuel_v274(
                config(3), engine_mode_by_lap={i: "Boost" for i in range(1, 4)},
                reserve_kg=0,
            )

    def test_planner_does_not_claim_v117_integration_or_start_a_race(self):
        result = plan_explicit_race_fuel_v274(
            config(3), engine_mode_by_lap={i: "Normal" for i in range(1, 4)},
            reserve_kg=1.0,
        )
        self.assertEqual(result["v117_integration_status"], "calculation_available_not_integrated")
        self.assertFalse(result["race_simulation_started"])


if __name__ == "__main__":
    unittest.main()
