"""V229 — circuit-aware setup recommendations and realistic speed envelopes.

The circuit geometry is sourced from V115. Setup levels and speed bands are
explicit game-design targets, not claims of measured telemetry. They are
bounded to plausible F1 ranges and remain separate from frozen V120 ratings.
"""
from __future__ import annotations

from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V115.f1_simplified_circuit_geometry_v115 import load_simplified_circuit_geometry_v115

PROVENANCE = "V115_SIMPLIFIED_GEOMETRY_PLUS_EXPLICIT_PROVISIONAL_GAME_TARGETS"
TOP_SPEED_BANDS_KMH = {
    "very_high": (340, 355),
    "high": (328, 345),
    "medium_high": (315, 335),
    "medium": (305, 325),
    "low": (292, 312),
}
CORNER_SPEED_BANDS_KMH = {
    "slow": (105, 150),
    "medium": (155, 215),
    "fast": (210, 280),
}


def _top_speed_band(straight_pct: float) -> tuple[int, int]:
    if straight_pct >= 60:
        return TOP_SPEED_BANDS_KMH["very_high"]
    if straight_pct >= 55:
        return TOP_SPEED_BANDS_KMH["high"]
    if straight_pct >= 50:
        return TOP_SPEED_BANDS_KMH["medium_high"]
    if straight_pct >= 42:
        return TOP_SPEED_BANDS_KMH["medium"]
    return TOP_SPEED_BANDS_KMH["low"]


def _setup_for_geometry(item: dict[str, Any]) -> dict[str, Any]:
    corner_share = (item["fast_corner_pct"] + item["medium_corner_pct"]
                    + item["slow_corner_pct"])
    straight = item["straight_pct"]
    # Relative 1–10 setup scales; 10 means maximum wing load.
    rear = max(2, min(10, round(2.0 + corner_share * 0.115)))
    front = max(1, min(10, rear - 1))
    if straight >= 60:
        rear = min(rear, 5)
        front = min(front, 4)
    elif straight >= 55:
        rear = min(rear, 6)
        front = min(front, 5)

    if item["slow_corner_pct"] >= 14:
        suspension = "souple à moyenne — privilégier motricité et vibreurs"
        differential = "sortie plutôt ouvert — favoriser la motricité"
    elif item["fast_corner_pct"] >= 23:
        suspension = "moyenne à ferme — stabilité dans les appuis rapides"
        differential = "équilibré — stabilité en appui"
    else:
        suspension = "moyenne — compromis stabilité/motricité"
        differential = "équilibré — réglage de départ"

    if straight >= 60:
        engine = "faible traînée — priorité vitesse de pointe"
        brake = "biais avant de départ : 55–57 %"
    elif item["slow_corner_pct"] >= 14:
        engine = "réponse progressive — priorité motricité"
        brake = "biais avant de départ : 54–56 %"
    else:
        engine = "équilibré — compromis vitesse/appui"
        brake = "biais avant de départ : 55–57 %"

    ride = ("bas, si les contrôles de plancher le permettent"
            if straight >= 55 and item["fast_corner_pct"] < 23
            else "moyen — préserver la stabilité et les vibreurs")
    return {
        "aileron_avant_charge_1_10": front,
        "aileron_arriere_charge_1_10": rear,
        "hauteur_de_caisse": ride,
        "mode_moteur_course": engine,
        "mode_moteur_qualification": "cartographie plus agressive, sous limite de fiabilité",
        "suspension": suspension,
        "repartition_freinage": brake,
        "differentiel": differential,
        "interpretation": "base de réglage automatique à affiner en essais libres",
    }


def build_realistic_circuit_setup_speed_profile_v229(gp: str) -> dict[str, Any]:
    circuits = {item["gp"]: item for item in load_simplified_circuit_geometry_v115()}
    if gp not in circuits:
        raise ValueError(f"V229 circuit inconnu : {gp!r}")
    item = circuits[gp]
    top_min, top_max = _top_speed_band(float(item["straight_pct"]))
    return {
        "gp": gp,
        "venue": item["venue"],
        "geometry": {
            "lap_length_km": item["lap_length_km"],
            "straight_pct": item["straight_pct"],
            "fast_corner_pct": item["fast_corner_pct"],
            "medium_corner_pct": item["medium_corner_pct"],
            "slow_corner_pct": item["slow_corner_pct"],
        },
        "recommended_setup": _setup_for_geometry(item),
        "speed_targets_kmh": {
            "maximum_on_straight_no_drs_no_tow": [top_min, top_max],
            "slow_corner_reference": list(CORNER_SPEED_BANDS_KMH["slow"]),
            "medium_corner_reference": list(CORNER_SPEED_BANDS_KMH["medium"]),
            "fast_corner_reference": list(CORNER_SPEED_BANDS_KMH["fast"]),
            "status": "PROVISIONAL_GAME_TARGET_BANDS",
        },
        "provenance": PROVENANCE,
        "limitations": [
            "The speed bands are design targets, not measured per-circuit speed traps or GPS corner traces.",
            "Actual speed must be calculated from car power, drag, downforce, tyre grip, mass, fuel, weather and track geometry.",
            "The recommended wing scales are relative game settings, not physical wing angles.",
            "DRS, slipstream, tow, wind and elevation effects are not included in this baseline.",
            "Free-practice driver/engineer feedback remains responsible for refining the recommended baseline.",
        ],
    }


def build_all_realistic_circuit_profiles_v229() -> tuple[dict[str, Any], ...]:
    profiles = tuple(build_realistic_circuit_setup_speed_profile_v229(gp)
                     for gp in OFFICIAL_GPS)
    if len(profiles) != 18 or tuple(p["gp"] for p in profiles) != OFFICIAL_GPS:
        raise ValueError("V229 must cover all 18 official circuits in calendar order")
    for profile in profiles:
        low, high = profile["speed_targets_kmh"]["maximum_on_straight_no_drs_no_tow"]
        if not (290 <= low < high <= 360):
            raise ValueError(f"V229 unrealistic top-speed envelope for {profile['gp']}")
        setup = profile["recommended_setup"]
        if not (1 <= setup["aileron_avant_charge_1_10"] <= 10
                and 1 <= setup["aileron_arriere_charge_1_10"] <= 10):
            raise ValueError(f"V229 wing setting outside 1..10 for {profile['gp']}")
    return profiles


def build_v229_readiness_report() -> dict[str, Any]:
    profiles = build_all_realistic_circuit_profiles_v229()
    return {
        "version": "V229",
        "circuit_count": len(profiles),
        "maximum_speed_target_min_kmh": min(
            p["speed_targets_kmh"]["maximum_on_straight_no_drs_no_tow"][0]
            for p in profiles
        ),
        "maximum_speed_target_max_kmh": max(
            p["speed_targets_kmh"]["maximum_on_straight_no_drs_no_tow"][1]
            for p in profiles
        ),
        "setup_recommendations": "AVAILABLE_AS_PROVISIONAL_BASELINES",
        "empirical_speed_calibration": "NOT_YET_AVAILABLE",
        "provenance": PROVENANCE,
        "frozen_rules_modified": False,
    }


__all__ = [
    "TOP_SPEED_BANDS_KMH", "CORNER_SPEED_BANDS_KMH",
    "build_realistic_circuit_setup_speed_profile_v229",
    "build_all_realistic_circuit_profiles_v229",
    "build_v229_readiness_report",
]
