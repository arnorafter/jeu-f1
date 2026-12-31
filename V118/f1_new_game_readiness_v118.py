"""V118 — evidence-based readiness audit for new-season generation.

V118 deliberately does not invent lap times, race distances, fuel loads,
setup optima, weather, or pit strategies. It reports what is actually
available and what still needs an approved source before V117 can be fed.
"""
from __future__ import annotations

import math
from urllib.parse import urlsplit
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS, load_official_roster_v114
from V115.f1_simplified_circuit_geometry_v115 import load_simplified_circuit_geometry_v115
from V116.f1_simplified_engine_inputs_v116 import (
    build_all_simplified_circuit_profiles_v116,
    load_driver_profiles_v116,
)
from V120.f1_car_potential_generator_v120 import build_car_potential_matrix_v120
from V272.official_race_distance_reference_v272 import get_official_race_distance_v272
from V302.readiness_pace_audit_v302 import audit_neutral_base_chronos_v302
from V359.driver_pace_readiness_audit_v359 import audit_driver_pace_readiness_v359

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
    base_chrono_audit = audit_neutral_base_chronos_v302()
    driver_pace_audit = audit_driver_pace_readiness_v359()

    if len(roster) != 18 or len(drivers) != 18:
        raise ValueError("V118 official roster/profile count must be exactly 18")
    if len({row["driver"] for row in roster}) != 18:
        raise ValueError("V118 official roster contains duplicate drivers")
    if {row["team"] for row in roster} != set(OFFICIAL_TEAMS):
        raise ValueError("V118 roster does not match the six validated teams")
    race_distances = tuple(get_official_race_distance_v272(gp) for gp in OFFICIAL_GPS)
    if len(geometry) != 18 or len(circuits) != 18 or len(race_distances) != 18:
        raise ValueError("V118 requires 18 geometry, engine circuit and sourced race-distance profiles")
    if tuple(item.get("gp") for item in race_distances) != OFFICIAL_GPS:
        raise ValueError("V118 V272 race-distance references must match official Grand Prix order")
    for item in race_distances:
        gp = item["gp"]
        laps = item.get("race_laps")
        distance = item.get("race_distance_km")
        circuit_length = item.get("circuit_length_km")
        source_url = item.get("source_url")
        if type(laps) is not int or not 3 <= laps <= 200:
            raise ValueError(f"V118 V272 race-distance reference has invalid race_laps for {gp}")
        if any(isinstance(value, bool) or not isinstance(value, (int, float))
               or not math.isfinite(value) or value <= 0
               for value in (distance, circuit_length)):
            raise ValueError(f"V118 V272 race-distance reference has invalid distances for {gp}")
        try:
            parsed_source_url = urlsplit(source_url) if isinstance(source_url, str) else None
            source_url_port = parsed_source_url.port if parsed_source_url is not None else None
        except ValueError:
            parsed_source_url = None
            source_url_port = -1
        if (parsed_source_url is None or parsed_source_url.scheme != "https"
                or not parsed_source_url.hostname or parsed_source_url.username
                or parsed_source_url.password or source_url_port == -1):
            raise ValueError(f"V118 V272 race-distance reference has no valid approved HTTPS source URL for {gp}")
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
        _item("base_pace", "Chronos neutres des 18 circuits", "available",
              "Ancres de qualification V130 + chronos détaillés V132 + raccord V275",
              "Les 18 chronos neutres sont vérifiés dans l'ordre officiel et raccordés aux plans V117. Ils restent distincts des gains voiture V120 et des effets pilote/réglages."),
        _item("driver_pace", "Conversion des caractéristiques pilote en secondes", "available",
              "Calibration approuvée et figée V318 + pont moteur V319",
              "Les 18 profils pilote sont calibrés sur les 18 GP (324 couples) et raccordés aux parcours de saison V103 et live V261. R reste exclu du calcul chronométrique."),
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
        "grand_prix_count": len(geometry), "car_potential_cells_count": len(car_potential),
        "base_chrono_count": base_chrono_audit["base_chrono_count"],
        "driver_pace_calibration_version": driver_pace_audit["calibration_version"],
        "driver_pace_bridge_version": driver_pace_audit["bridge_version"],
        "driver_pace_driver_gp_rows": driver_pace_audit["driver_gp_rows"],
        "setup_parameters": list(SETUP_PARAMETERS_V118),
        "checks": checks, "missing_categories": missing, "partial_categories": partial,
        "generation_policy": "fail_closed_no_unapproved_defaults",
        "message": ("Les 18 chronos neutres de circuit, les distances et le carburant sont disponibles. "
                    "La génération complète reste verrouillée tant que la politique d'incidents/Safety Car "
                    "et les entrées partielles ne sont pas raccordées."),
    }


__all__ = ["SETUP_PARAMETERS_V118", "build_new_game_readiness_v118"]
