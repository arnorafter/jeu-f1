"""V232 — per-car powertrain evidence dossier.

The game roster is a custom multi-era grid. V120 ratings are frozen game
ratings, not measured horsepower/torque. FIA 2024 rules are kept as a
comparison reference only and are never silently imposed on every car.
"""
from __future__ import annotations

from collections import Counter
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_TEAMS
from V228.f1_vehicle_physical_characteristics_register_v228 import (
    build_vehicle_physical_register_v228,
)
from V230.f1_regulatory_and_measured_vehicle_baseline_v230 import (
    load_regulatory_vehicle_baseline_v230,
)

ENGINE_SUPPLIER_CONTEXT = {
    "Ferrari": {
        "supplier": "Ferrari",
        "game_assignment_status": "USER_VALIDATED",
        "frozen_rating_status": "V120_APPROVED",
    },
    "Honda": {
        "supplier": "Honda",
        "game_assignment_status": "USER_VALIDATED",
        "frozen_rating_status": "V120_APPROVED",
    },
    "Mercedes": {
        "supplier": "Mercedes",
        "game_assignment_status": "USER_VALIDATED",
        "frozen_rating_status": "V120_APPROVED",
    },
    "Renault": {
        "supplier": "Renault",
        "game_assignment_status": "USER_VALIDATED",
        "frozen_rating_status": "V120_APPROVED",
    },
}


def build_car_powertrain_evidence_register_v232() -> dict[str, Any]:
    source = build_vehicle_physical_register_v228()
    regulatory = load_regulatory_vehicle_baseline_v230()
    cars = []
    for car in source["cars"]:
        known = car["known_static_characteristics"]
        supplier = known["engine_supplier"]
        if supplier not in ENGINE_SUPPLIER_CONTEXT:
            raise ValueError(f"V232 missing validated supplier context for {supplier}")
        cars.append({
            "car_id": car["car_id"],
            "driver": car["driver"],
            "team": car["team"],
            "powertrain": {
                **ENGINE_SUPPLIER_CONTEXT[supplier],
                "supplier": supplier,
                "frozen_game_ratings": dict(known["engine_ratings"]),
                "rating_units": "GAME_RATING_POINTS_NOT_PHYSICAL_UNITS",
                "actual_power_kw": None,
                "actual_torque_nm": None,
                "rpm_power_curve": None,
                "rpm_torque_curve": None,
                "gear_ratios": None,
                "gearbox_final_drive": None,
                "source_for_missing_physical_values": None,
            },
            "chassis": {
                "frozen_game_ratings": dict(known["chassis_ratings"]),
                "rating_units": "GAME_RATING_POINTS_NOT_PHYSICAL_UNITS",
                "drag_area_m2": None,
                "downforce_map": None,
                "dry_mass_kg": None,
                "source_for_missing_physical_values": None,
            },
            "reference_regulation_2024": {
                "status": "COMPARISON_ONLY_NOT_ASSIGNED_TO_THIS_MULTI_ERA_CAR",
                "ice_displacement_l": regulatory["regulatory_constraints"]["ice_displacement_l"]["value"],
                "ice_cylinders": regulatory["regulatory_constraints"]["ice_cylinders"]["value"],
                "max_fuel_flow_kg_per_hour": regulatory["regulatory_constraints"]["maximum_fuel_mass_flow_kg_per_hour"]["value"],
                "max_mguk_power_kw": regulatory["regulatory_constraints"]["maximum_mguk_power_kw"]["value"],
            },
            "physical_readiness": "NOT_READY_TEAM_SPECIFIC_POWERTRAIN_AND_AERO_DATA_MISSING",
        })

    counts = Counter(car["team"] for car in cars)
    if len(cars) != 18 or set(counts) != set(OFFICIAL_TEAMS) or any(counts[t] != 3 for t in OFFICIAL_TEAMS):
        raise ValueError("V232 must contain the 18 validated cars, three per team")
    if {car["powertrain"]["supplier"] for car in cars} != set(ENGINE_SUPPLIER_CONTEXT):
        raise ValueError("V232 supplier coverage differs from validated V120 assignments")
    if any(car["powertrain"]["actual_power_kw"] is not None
           or car["powertrain"]["actual_torque_nm"] is not None
           or car["chassis"]["drag_area_m2"] is not None
           or car["chassis"]["downforce_map"] is not None
           for car in cars):
        raise ValueError("V232 must not fabricate unpublished physical specifications")

    return {
        "version": "V232",
        "car_count": len(cars),
        "team_count": len(counts),
        "cars_per_team": dict(counts),
        "engine_supplier_count": len(ENGINE_SUPPLIER_CONTEXT),
        "cars_with_traceable_frozen_game_ratings": len(cars),
        "cars_with_verified_team_specific_physical_power_data": 0,
        "cars_with_verified_team_specific_aero_data": 0,
        "cars": cars,
        "data_policy": [
            "V120 ratings remain approved game balance values and are not converted to horsepower, torque, kg or aerodynamic coefficients.",
            "FIA 2024 constraints are comparison references only because the game's six-team grid is a custom multi-era composition.",
            "Do not fill actual engine power, torque curves, gearing, drag, downforce or dry mass without a traceable specification for the relevant car/era.",
            "A supplier name alone does not prove that two cars used the same homologation, mapping, installation or aerodynamic package.",
        ],
        "governance": {
            "v120_ratings_changed": False,
            "v120_engine_assignments_changed": False,
            "v228_physical_register_overwritten": False,
            "sporting_rules_changed": False,
        },
    }


__all__ = ["ENGINE_SUPPLIER_CONTEXT", "build_car_powertrain_evidence_register_v232"]
