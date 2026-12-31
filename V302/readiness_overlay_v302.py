"""V302 — reconcile the public readiness report with integrated F1 subsystems.

This overlay reports implemented capabilities accurately while keeping the
production launch blocked until an approved incident and Safety Car policy
exists.
"""
from __future__ import annotations

from typing import Any

from V118.f1_new_game_readiness_v118 import build_new_game_readiness_v118


def build_new_game_readiness_v302() -> dict[str, Any]:
    report = build_new_game_readiness_v118()
    updates = {
        "circuit_geometry": (
            "available",
            "V115 simplified geometry for the 18 official circuits; quality caveats retained",
            "The 18 circuit lengths and geometric distributions are available. V40 physical factors remain neutral simplifications, not measured physical values; this limitation is preserved explicitly.",
        ),
        "base_pace": (
            "available",
            "V130/V132 neutral circuit chronos + V275 plan binding",
            "All 18 neutral circuit lap references are verified in official GP order "
            "and bound to V117 plans. They remain separate from car potential V120 "
            "and driver pace; no driver-rating coefficient is inferred.",
        ),
        "driver_pace": (
            "in_development",
            "Driver profiles V51/V116; no approved driver-to-seconds calibration",
            "The 12 validated driver characteristics are available, but their "
            "conversion into an approved per-driver lap-time delta is not calibrated. "
            "No seconds-per-rating coefficient is invented.",
        ),
        "race_distance": (
            "available",
            "V272 official race-distance reference",
            "Official lap counts are supplied for all 18 circuits, including distinct "
            "Hockenheim 2019 and Nürburgring 2020 references.",
        ),
        "fuel": (
            "available",
            "V282 race-fuel calculation + V40 consumption model",
            "Missing initial fuel is calculated per driver and GP from the sourced lap "
            "count, V40 Performance consumption, the V51 tactics rating and the approved "
            "two-lap reserve. Explicit payload values retain priority.",
        ),
        "settings": (
            "available",
            "V236/V322 practice ranges + V253/V257 54-fiche validation and V119 race binding",
            "The eight validated settings are presented as numeric engineer ranges; the player "
            "chooses every value manually. V257 validates all 54 human fiches and 432 choices "
            "against their finalized ranges, supplies 15 non-cheating rival drivers, and V253 "
            "binds approved dry-race setup penalties to all 18 cars on every GP plan. Wet-race "
            "setup physics remains outside this dry-only integration.",
        ),
        "tyre_strategy": (
            "in_development",
            "V284–V288 slick strategy + V294/V295 rain integration",
            "Player and opponent slick strategies are bound to race plans and validated. "
            "V294 applies the existing rain response to slick tyres; intermediate/wet "
            "compounds and automatic compound-switch strategy are not implemented.",
        ),
        "weather_safety_car": (
            "in_development",
            "V292/V295/V321 deterministic season-weather pipeline",
            "Generated weather timelines are connected to the 18-GP season and the "
            "rain-enabled launch adapter. This does not provide a production incident "
            "generator or a dynamic Safety Car decision policy.",
        ),
        "incident_policy": (
            "missing",
            "V127/V128 dynamic incident and Safety Car contract",
            "The contract and validation bridge exist, but no approved production source "
            "of incidents or Safety Car decision policy is connected. No incident rate, "
            "threshold, timing or default event is invented.",
        ),
    }
    for item in report["checks"]:
        update = updates.get(item["key"])
        if update is not None:
            item["status"], item["source"], item["detail"] = update

    report["missing_categories"] = [
        item["key"] for item in report["checks"] if item["status"] == "missing"
    ]
    report["partial_categories"] = [
        item["key"] for item in report["checks"] if item["status"] == "partial"
    ]
    report["development_categories"] = [
        item["key"] for item in report["checks"]
        if item["status"].startswith("in_development")
    ]
    report["ready_for_simulation"] = False
    report["simulation_started"] = False
    report["readiness_overlay_version"] = "V302"
    report["message"] = (
        "Les chronos neutres des 18 circuits, les distances, le carburant, les "
        "stratégies slick, la météo de saison et le parcours complet des réglages secs "
        "(54 fiches humaines contrôlées et malus raccordés au moteur) disposent de "
        "raccordements identifiés. Le rythme individuel pilote et les composés pluie "
        "restent en développement. Le lancement demeure verrouillé : aucune politique "
        "de production incidents/Safety Car n'est encore approuvée."
    )
    return report


__all__ = ["build_new_game_readiness_v302"]
