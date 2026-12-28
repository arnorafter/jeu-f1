"""V118 — evidence-based readiness audit for new-season generation.

V118 deliberately does not invent lap times, race distances, fuel loads,
setup optima, weather, or pit strategies. It reports what is actually
available and what still needs an approved source before V117 can be fed.
"""
from __future__ import annotations

from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS, load_official_roster_v114
from V115.f1_simplified_circuit_geometry_v115 import load_simplified_circuit_geometry_v115
from V116.f1_simplified_engine_inputs_v116 import (
    build_all_simplified_circuit_profiles_v116,
    load_driver_profiles_v116,
)
from V120.f1_car_potential_generator_v120 import build_car_potential_matrix_v120
from V272.official_race_distance_reference_v272 import get_official_race_distance_v272
from V290.verified_race_weather_dataset_v290 import load_verified_race_weather_reference_v290

SETUP_PARAMETERS_V118 = (
    "front_wing", "rear_wing", "ride_height", "engine_race_mode",
    "engine_qualifying_mode", "suspension", "brake_balance", "differential",
)


def _item(key: str, label: str, status: str, source: str, detail: str) -> dict[str, str]:
    return {"key": key, "label": label, "status": status, "source": source, "detail": detail}


def build_new_game_readiness_v118() -> dict[str, Any]:
    """Return a deterministic audit; never fills missing game inputs with guesses."""
    roster = load_official_roster_v114()
    geometry = load_simplified_circuit_geometry_v115()
    drivers = load_driver_profiles_v116()
    circuits = build_all_simplified_circuit_profiles_v116()
    car_potential = build_car_potential_matrix_v120()

    if len(roster) != 18 or len(drivers) != 18:
        raise ValueError("V118 official roster/profile count must be exactly 18")
    if len({row["driver"] for row in roster}) != 18:
        raise ValueError("V118 official roster contains duplicate drivers")
    if {row["team"] for row in roster} != set(OFFICIAL_TEAMS):
        raise ValueError("V118 roster does not match the six validated teams")
    race_distances = tuple(get_official_race_distance_v272(gp) for gp in OFFICIAL_GPS)
    race_weather = load_verified_race_weather_reference_v290()
    if tuple(race_weather) != OFFICIAL_GPS:
        raise ValueError("V118 V290 weather reference must cover the exact 18-GP calendar")
    if len(geometry) != 18 or len(circuits) != 18 or len(race_distances) != 18:
        raise ValueError("V118 requires 18 geometry, engine circuit and sourced race-distance profiles")
    if any(type(item.get("race_laps")) is not int or item["race_laps"] < 3 for item in race_distances):
        raise ValueError("V118 V272 race-distance reference is incomplete")
    if tuple(item["gp"] for item in geometry) != OFFICIAL_GPS:
        raise ValueError("V118 circuit geometry order differs from the validated calendar")
    if len(car_potential) != 108:
        raise ValueError("V118 approved car-potential matrix must contain 108 cells")

    checks = [
        _item("roster_calendar", "Pilotes et calendrier", "available",
              "Roster officiel V53 + calendrier V114",
              "18 pilotes, 6 écuries, 3 pilotes par écurie et 18 GP dans l'ordre validé."),
        _item("circuit_geometry", "Géométrie des circuits", "partial",
              "Classeur de calibration — géométrie V115",
              "18 longueurs et répartitions géométriques disponibles ; les facteurs physiques V40 à 1.0 sont des simplifications neutres, pas des mesures."),
        _item("car_potential", "Potentiel moteur et châssis", "available",
              "Classeur approuvé Notes_figees_moteurs_chassis_F1.xlsx — V120",
              "Les 18 profils de sollicitations et les 108 résultats moteur/châssis/voiture sont intégrés et recalculés à l’identique du classeur figé. Ce potentiel statique n’est pas un chrono de base."),
        _item("base_pace", "Chronos de base et rythme pilote", "missing",
              "Aucune calibration approuvée raccordée au générateur",
              "Les chronos neutres propres aux 18 circuits sont maintenant fournis par V132 et raccordés à V117 ; la conversion des caractéristiques pilote en secondes reste non calibrée et bloque encore le rythme individuel de production."),
        _item("race_distance", "Distance et nombre de tours", "available",
              "Référentiel V272 — dernière course réelle de F1 sur chacun des 18 tracés",
              "Les nombres de tours des 18 GP sont sourcés et intégrés dans V117 ; Hockenheim et Nürburgring restent deux références distinctes."),
        _item("fuel", "Carburant et consommation", "available",
              "V282 — modèle de consommation V40 + note tactics V51 + réserve de deux tours",
              "V119 calcule les charges manquantes par pilote et par GP en mode Performance ; V91 applique le même facteur tactique à la consommation réelle de chaque tour. Les charges explicitement fournies restent prioritaires."),
        _item("settings", "Réglages de la voiture", "partial",
              "Snapshots approuvés V248–V251, pont de course V253 et IA adverse V254",
              "Les optima sont disponibles sans être révélés. V254 permet aux cinq écuries adverses de choisir trois séances et huit valeurs imparfaites ; le choix joueur et le raccord complet au lanceur V119 restent à terminer."),
        _item("tyre_strategy", "Pneus et stratégie", "partial",
              "Validation sèche V94 / fenêtres par portion V255",
              "V255 compare chaque portion aux fenêtres sec 0–20, intermédiaire 30–60 et pluie 70–100, avec transitions 21–29 et 61–69. La physique intermédiaire/pluie et ses effets chronométriques restent à intégrer."),
        _item("weather", "Météo de course", "available",
              "V290 — 18 paires de températures de course, OpenF1 et rapports officiels Pirelli/Haas",
              "Les températures d'air et de piste des 18 GP sont vérifiées, sourcées et injectées automatiquement par V119. Les données proviennent exclusivement de la session Race."),
        _item("safety_car", "Safety Car dynamique", "partial",
              "Orchestration V98-V103 / pont strict V128",
              "Les déploiements ne sont pas préprogrammés ; une politique d'incidents dynamique de production reste à finaliser."),
        _item("incident_policy", "Génération d'incidents et décision Safety Car dynamique", "missing",
              "Contrat de contexte V127 + pont strict V128",
              "Le contexte physique de chaque tour est disponible, mais aucune source d'incidents ni politique Safety Car de production n'est encore définie. Les deux dépendances restent obligatoires ; aucun taux, seuil ou événement par défaut n'est activé."),
    ]
    missing = [entry["key"] for entry in checks if entry["status"] == "missing"]
    partial = [entry["key"] for entry in checks if entry["status"] == "partial"]
    return {
        "schema_version": 1, "audit_version": "V118",
        "ready_for_simulation": False, "simulation_started": False,
        "driver_count": len(roster), "team_count": len(OFFICIAL_TEAMS),
        "grand_prix_count": len(geometry), "car_potential_cells_count": len(car_potential),
        "setup_parameters": list(SETUP_PARAMETERS_V118),
        "checks": checks, "missing_categories": missing, "partial_categories": partial,
        "generation_policy": "fail_closed_no_unapproved_defaults",
        "message": ("Le roster et le calendrier sont prêts. La génération complète de saison "
                    "reste verrouillée tant que les données de chronos, distances, carburant "
                    "et réglages ne disposent pas de sources approuvées."),
    }


__all__ = ["SETUP_PARAMETERS_V118", "build_new_game_readiness_v118"]
