"""V129 — auditable inventory of approved game inputs and historical evidence.

Historical telemetry is exposed as descriptive context only. This module never
converts historical data into game pace, distance, fuel, setup, tyre, pit-loss,
weather, incident, or Safety Car defaults.
"""
from __future__ import annotations

from typing import Any

from V115.f1_simplified_circuit_geometry_v115 import load_simplified_circuit_geometry_v115
from V120.f1_car_potential_generator_v120 import build_car_potential_matrix_v120
from V123.f1_historical_race_reference_v123 import load_race_reference_v123


def _category(key: str, label: str, status: str, source: str, detail: str) -> dict[str, str]:
    return {"key": key, "label": label, "status": status, "source": source, "detail": detail}


def build_source_evidence_audit_v129(
    *,
    race_reference: dict[str, Any] | None = None,
    geometry: list[dict[str, Any]] | None = None,
    car_potential: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Build a read-only evidence map; injected arguments exist for deterministic tests."""
    reference = race_reference if race_reference is not None else load_race_reference_v123()
    circuits = geometry if geometry is not None else list(load_simplified_circuit_geometry_v115())
    potential = car_potential if car_potential is not None else list(build_car_potential_matrix_v120())

    gp_rows = reference.get("grand_prix", [])
    if not isinstance(gp_rows, list) or len(gp_rows) != 18:
        raise ValueError("V129 requires the complete 18-GP historical reference index")
    if len(circuits) != 18 or len(potential) != 108:
        raise ValueError("V129 requires 18 geometry profiles and 108 approved car-potential cells")
    if any(not isinstance(row, dict) for row in gp_rows):
        raise ValueError("V129 historical GP reference index is malformed")
    by_gp = {row.get("gp"): row for row in gp_rows}
    if len(by_gp) != 18:
        raise ValueError("V129 historical GP reference index contains duplicate GP names")

    per_gp = []
    for circuit in circuits:
        gp = circuit.get("gp")
        if gp not in by_gp:
            raise ValueError(f"V129 geometry GP is absent from historical index: {gp!r}")
        ref = by_gp[gp]
        sessions = ref.get("sessions", [])
        per_gp.append({
            "gp": gp,
            "geometry": {
                "lap_length_km": circuit.get("lap_length_km"),
                "status": circuit.get("profile_status", "unknown"),
                "usage": "geometry_context_only",
            },
            "historical_reference": {
                "status": ref.get("status"),
                "race_session_count": ref.get("race_session_count", 0),
                "valid_lap_observations": ref.get("valid_lap_observations", 0),
                "median_lap_s": ref.get("median_lap_s"),
                "observed_race_laps_median": ref.get("observed_race_laps_median"),
                "stint_count": ref.get("stint_count", 0),
                "pit_stop_observations": ref.get("pit_stop_observations", 0),
                "weather_observations": sum(
                    int(session.get("weather_observations", 0) or 0)
                    for session in sessions if isinstance(session, dict)
                ),
                "usage": "historical_reference_only",
            },
        })

    matched = int(reference.get("matched_gp_count", 0))
    unmatched = list(reference.get("unmatched_gps", []))
    session_count = int(reference.get("race_session_count", 0))
    categories = [
        _category("roster_calendar", "Roster et calendrier", "available",
                  "V53 / V114", "18 pilotes, 6 écuries et calendrier de 18 GP validés."),
        _category("circuit_geometry", "Géométrie des circuits", "partial",
                  "V115 / classeur de calibration", "18 profils géométriques simplifiés ; ils ne déterminent pas les distances de course."),
        _category("car_potential", "Potentiel moteur et châssis", "available",
                  "Classeur figé approuvé / V120", "108 cellules approuvées (18 GP × 6 équipes), calcul statique uniquement."),
        _category("historical_pace_reference", "Chronos historiques descriptifs", "reference_only",
                  "OpenF1 2024 / V123", f"{matched}/18 GP couverts sur {session_count} courses principales ; ces chronos ne sont pas des chronos de base du jeu."),
        _category("base_pace", "Chronos de base du jeu", "missing",
                  "Aucune calibration approuvée raccordée", "Aucun temps de base par voiture ni conversion validée des notes pilote/voiture en secondes."),
        _category("race_distance", "Distance et nombre de tours du jeu", "missing",
                  "Aucune règle de course approuvée raccordée", "Les tours observés en 2024 restent des références historiques ; ils ne définissent pas les distances de la saison du jeu."),
        _category("fuel", "Carburant et consommation", "missing",
                  "Aucune calibration approuvée raccordée", "Aucune charge initiale ni consommation validée n'est générée."),
        _category("settings", "Optima des huit réglages", "missing",
                  "Contrat des réglages validé ; table d'optima absente", "Aucune valeur optimale par GP ni plage ingénieur approuvée n'est disponible."),
        _category("tyre_strategy", "Pneus et stratégie", "partial",
                  "Règles validées / V94 / V123", "V94 valide des plans slick fournis ; l'historique donne des relais descriptifs, pas une stratégie ou une dégradation du jeu."),
        _category("pit_loss", "Perte de temps aux stands", "reference_only",
                  "OpenF1 2024 / V123", "Des durées historiques de stands existent sur les GP couverts ; aucune calibration de perte de voie des stands du jeu n'est approuvée."),
        _category("weather", "Météo de course", "reference_only",
                  "OpenF1 2024 / V123", "Des médianes météo historiques existent ; aucun générateur météo de saison approuvé n'est raccordé."),
        _category("incident_policy", "Incidents et Safety Car dynamiques", "missing",
                  "Contrat V127 / pont V128", "Les observations historiques ne définissent ni générateur d'incidents ni politique Safety Car de production."),
    ]
    return {
        "audit_version": "V129",
        "source_year": reference.get("source_year"),
        "historical_reference": {
            "source": reference.get("source"),
            "source_archive": reference.get("source_archive"),
            "game_gp_count": int(reference.get("game_gp_count", 18)),
            "matched_gp_count": matched,
            "unmatched_gps": unmatched,
            "race_session_count": session_count,
            "usage_policy": "historical_reference_only",
        },
        "car_potential": {"cell_count": len(potential), "status": "approved_static_engine_chassis_only"},
        "categories": categories,
        "grand_prix": per_gp,
        "production_generation": {
            "ready": False,
            "generated": False,
            "simulation_started": False,
            "blocked_categories": [row["key"] for row in categories if row["status"] == "missing"],
            "policy": "fail_closed_no_unapproved_defaults",
        },
        "usage_policy": "historical_reference_only_no_game_input_generation",
    }


__all__ = ["build_source_evidence_audit_v129"]
