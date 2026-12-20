"""Synthetic V117 fixtures for adapter and web API tests only."""
from f1_simplified_engine_inputs_v116 import load_driver_profiles_v116


def synthetic_complete_input():
    drivers = [
        {
            "driver": profile.driver,
            "base_lap_time_s": 91.0 + index * 0.01,
            "initial_fuel_kg": 110.0,
            "starting_compound": "Medium",
            "crew_skill": 70,
            "pace_variation_s": 0.0,
        }
        for index, profile in enumerate(load_driver_profiles_v116())
    ]
    gps = (
        "Abu Dhabi", "Mexico", "Canada", "Brazil", "Australia", "Silverstone",
        "Monza", "Imola", "Espagne", "Autriche", "Hockenheim", "Nürburgring",
        "Zandvoort", "Japon", "Belgique", "Bahreïn", "États-Unis", "Chine",
    )
    rounds = []
    profiles = load_driver_profiles_v116()
    for index, gp in enumerate(gps):
        rounds.append({
            "gp": gp, "race_laps": 5, "air_temp_c": 22.0,
            "track_temp_c": 30.0, "pit_lane_loss_s": 18.0, "seed": 20261220 + index,
            "pit_plans": [
                {"driver": profile.driver, "lap": 2, "compound": "Soft"}
                for profile in profiles
            ],
            "safety_car": (
                {"deploy_lap": 2, "queue_lap": 3, "release_lapped_cars": True,
                 "call_in_lap": 4, "restart_lap": 5}
                if index == 0 else None
            ),
        })
    return {"schema_version": 1, "drivers": drivers, "rounds": rounds}
