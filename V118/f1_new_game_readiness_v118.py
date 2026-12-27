"""V118 — evidence-based readiness audit for new-season generation.

V118 deliberately does not invent lap times, race distances, fuel loads,
setup optima, weather, or pit strategies. It reports what is actually
available and what still needs an approved source before V117 can be fed.
"""
from __future__ import annotations

from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS, load_official_roster_v114
from V115.f1_simplified_circuit_geometry_v115 import load_simplified_circuit_geometry_v115
from V272.official_race_distance_reference_v272 import build_official_race_distance_reference_v272
from V116.f1_simplified_engine_inputs_v116 import (
    build_all_simplified_circuit_profiles_v116,
    load_driver_profiles_v116,
)
from V120.f1_car_potential_generator_v120 import build_car_potential_matrix_v120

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
    race_distances = build_official_race_distance_reference_v272()
    drivers = load_driver_profiles_v116()
    circuits = build_all_simplified_circuit_profiles_v116()
    car_potential = build_car_potential_matrix_v120()

    if len(roster) != 18 or len(drivers) != 18:
        raise ValueError("V118 official roster/profile count must be exactly 18")
    if len({row["driver"] for row in roster}) != 18:
        raise ValueError("V118 official roster contains duplicate drivers")
    if {row["team"] for row in roster} != set(OFFICIAL_TEAMS):
        raise ValueError("V118 roster does not match the six validated teams")
    if len(geometry) != 18 or len(circuits) != 18:
        raise ValueError("V118 requires 18 geometry and engine circuit profiles")
    if len(race_distances) != 18 or tuple(row["gp"] for row in race_distances) != OFFICIAL_GPS:
        raise ValueError("V118 requires official race-distance references for all 18 GPs")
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
        _item("base_pace", "Chronos de base et rythme pilote", "partial",
              "V132 / V130 — 16 ancres de qualification 2024 ; notes V53",
              "Les chronos neutres existent pour 16 circuits ; Hockenheim et Nürburgring et la conversion des 18 profils pilote en rythme de course restent à raccorder sans coefficients exploratoires."),
        _item("race_distance", "Distance et nombre de tours", "available",
              "V272 — dernières courses F1 réellement disputées sur les 18 tracés",
              "Les 18 nombres de tours et distances officielles publiées sont intégrés au manifeste V264 ; la longueur géométrique V115 reste distincte."),
        _item("fuel", "Carburant et consommation", "available",
              "V279/V280 — calcul V40 en mode Performance avec deux tours de réserve",
              "Le lanceur remplace le carburant de construction V117 par le calcul V279 pour chaque GP avant de démarrer la simulation ; aucune saisie de carburant n'est requise."),
        _item("settings", "Réglages de la voiture", "partial",
              "Snapshots approuvés V248–V251, pont de course V253 et IA adverse V254",
              "Les optima sont disponibles sans être révélés. V254 permet aux cinq écuries adverses de choisir trois séances et huit valeurs imparfaites ; le choix joueur et le raccord complet au lanceur V119 restent à terminer."),
        _item("tyre_strategy", "Pneus et stratégie", "partial",
              "Validation sèche V94 / fenêtres par portion V255",
              "V255 compare chaque portion aux fenêtres sec 0–20, intermédiaire 30–60 et pluie 70–100, avec transitions 21–29 et 61–69. La physique intermédiaire/pluie et ses effets chronométriques restent à intégrer."),
        _item("weather_safety_car", "Météo et Safety Car", "partial",
              "Entrées explicites V117 / orchestration V98-V103",
              "Le constructeur accepte des plans explicites ; aucun calendrier météo ou événementiel de saison n'est inventé. Le nouveau pont V128 refuse les Safety Cars préprogrammées."),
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
        "grand_prix_count": len(geometry), "race_distance_reference_count": len(race_distances),
        "car_potential_cells_count": len(car_potential),
        "setup_parameters": list(SETUP_PARAMETERS_V118),
        "checks": checks, "missing_categories": missing, "partial_categories": partial,
        "generation_policy": "fail_closed_no_unapproved_defaults",
        "message": ("Le roster, les 18 nombres de tours et le calcul automatique du carburant sont désormais raccordés. "
                    "La saison reste verrouillée tant que les chronos individuels, le payload V117 complet "
                    "et la politique dynamique d'incidents/Safety Car ne sont pas reliés de bout en bout."),
    }


__all__ = ["SETUP_PARAMETERS_V118", "build_new_game_readiness_v118"]
