from V282.tactical_profile_source_audit_v282 import inspect_tactical_rating_source_v282


def test_v282_reports_authoritative_v51_tactical_profile_field_without_mutation():
    result = inspect_tactical_rating_source_v282()
    assert result["driver_count"] == 18
    assert result["source"].startswith("pinned f1_driver_ai_v51.py")
    assert result["ratings_modified"] is False
    assert len(result["profile_fields"]) > 0
    # The candidate is reported from the pinned dataclass; no field name is guessed here.
    print("V282_TACTICAL_PROFILE_SOURCE_AUDIT:", result)


def test_v282_tactical_fuel_rule_matches_validated_one_percent_per_point():
    from V282.tactical_profile_source_audit_v282 import (
        adjusted_fuel_burn_v282, tactic_fuel_multiplier_v282,
    )
    assert tactic_fuel_multiplier_v282(60) == 1.15
    assert tactic_fuel_multiplier_v282(75) == 1.0
    assert tactic_fuel_multiplier_v282(100) == 0.75
    assert adjusted_fuel_burn_v282(2.0, 60) == 2.3
    assert adjusted_fuel_burn_v282(2.0, 75) == 2.0
    assert adjusted_fuel_burn_v282(2.0, 100) == 1.5


def test_v282_rejects_invalid_tactical_ratings_and_base_burn():
    from V282.tactical_profile_source_audit_v282 import (
        adjusted_fuel_burn_v282, tactic_fuel_multiplier_v282,
    )
    for invalid in (59, 101, True, 75.0, "75"):
        try:
            tactic_fuel_multiplier_v282(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError(f"invalid tactical rating accepted: {invalid!r}")
    for invalid in (0, -1, True, float("nan"), float("inf"), "2"):
        try:
            adjusted_fuel_burn_v282(invalid, 75)
        except ValueError:
            pass
        else:
            raise AssertionError(f"invalid base burn accepted: {invalid!r}")


def test_v282_reads_the_confirmed_tactics_field_and_builds_per_driver_fuel():
    from V282.tactical_profile_source_audit_v282 import driver_tactics_v282
    profiles = __import__("V116.f1_simplified_engine_inputs_v116", fromlist=["load_driver_profiles_v116"]).load_driver_profiles_v116()
    assert len(profiles) == 18
    assert [driver_tactics_v282(profile) for profile in profiles] == [profile.tactics for profile in profiles]


def test_v282_scales_only_fuel_burn_in_a_fresh_physics_config():
    from f1_race_physics_v40 import PhysicsConfig
    from V282.tactical_profile_source_audit_v282 import physics_config_for_tactics_v282
    original = PhysicsConfig()
    scaled = physics_config_for_tactics_v282(original, 60)
    assert scaled is not original
    assert scaled.fuel_burn_kg_per_km == original.fuel_burn_kg_per_km * 1.15
    assert original.fuel_burn_kg_per_km != scaled.fuel_burn_kg_per_km
    for field in ("compounds", "tyre_wear_per_km", "engine_mode_factors"):
        if hasattr(original, field):
            assert getattr(scaled, field) == getattr(original, field)


def test_v282_plans_per_driver_fuel_with_two_lap_reserve():
    from types import SimpleNamespace
    from f1_race_physics_v40 import PhysicsConfig, Weather
    from V116.f1_simplified_engine_inputs_v116 import build_simplified_circuit_profile_v116
    from V282.tactical_profile_source_audit_v282 import plan_race_fuel_v282
    config = SimpleNamespace(
        race_laps=60, circuit=build_simplified_circuit_profile_v116("Monza"),
        weather=Weather(), physics_config=PhysicsConfig(),
    )
    low = plan_race_fuel_v282(config, 60)
    neutral = plan_race_fuel_v282(config, 75)
    high = plan_race_fuel_v282(config, 100)
    assert low["initial_fuel_kg"] > neutral["initial_fuel_kg"] > high["initial_fuel_kg"]
    assert low["reserve_laps"] == neutral["reserve_laps"] == high["reserve_laps"] == 2
    from f1_race_physics_v40 import ENGINE_MODES
    base_burn = (
        config.physics_config.fuel_burn_kg_per_km * config.circuit.lap_distance_km
        * config.circuit.engine_load_index * ENGINE_MODES["Performance"]
        * config.weather.wind_factor
    )
    assert low["initial_fuel_kg"] == round(62 * base_burn * 1.15, 6)


def test_v91_actual_per_lap_fuel_burn_uses_each_drivers_tactics_rating():
    from f1_race_physics_v40 import CircuitProfile, PhysicsConfig, Weather, ENGINE_MODES
    from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91, simulate_integrated_race_v91
    from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116
    from V282.tactical_profile_source_audit_v282 import tactic_fuel_multiplier_v282

    profiles = load_driver_profiles_v116()
    cars = tuple(
        RaceCarV91(
            car_id=f"TACTIC-{index:02d}", profile=profile,
            base_lap_time_s=90.0, initial_fuel_kg=100.0,
            starting_compound="Medium",
        )
        for index, profile in enumerate(profiles, 1)
    )
    circuit = CircuitProfile("V282 fuel integration test", 5.0)
    weather = Weather(air_temp_c=22.0, track_temp_c=30.0)
    physics = PhysicsConfig()
    config = RaceConfigV91(
        race_laps=2, circuit=circuit, weather=weather,
        physics_config=physics, require_two_slick_compounds=False,
        seed=20261228,
    )
    result = simulate_integrated_race_v91(cars, config)
    first_lap = {entry.driver: entry for entry in result.physics_ledger if entry.lap == 1}
    assert len(first_lap) == 18
    base_burn = (
        physics.fuel_burn_kg_per_km * circuit.lap_distance_km
        * circuit.engine_load_index * ENGINE_MODES["Normal"] * weather.wind_factor
    )
    for profile in profiles:
        entry = first_lap[profile.driver]
        expected = base_burn * tactic_fuel_multiplier_v282(profile.tactics)
        assert abs((entry.fuel_before_kg - entry.fuel_after_kg) - expected) < 1e-6
