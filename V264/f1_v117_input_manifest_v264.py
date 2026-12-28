"""V264 — field-level inventory for the strict V117 season input contract.

This module describes required inputs and their source status. It deliberately
does not fabricate lap times, fuel loads, race distances, weather, pit plans,
or crew ratings.
"""
from __future__ import annotations

from collections import Counter
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS, load_official_roster_v114
from V115.f1_simplified_circuit_geometry_v115 import load_simplified_circuit_geometry_v115
from V275.circuit_base_chrono_binding_v275 import build_circuit_base_chrono_by_gp_v275


_DRIVER_FIELDS = (
    {
        "key": "driver", "label": "Pilote officiel",
        "status": "available", "source": "Roster officiel V114/V53",
        "detail": "Identité du pilote fournie par le roster officiel.",
    },
    {
        "key": "initial_fuel_kg", "label": "Carburant initial",
        "status": "calculation_not_integrated", "source": "Règle de marge carburant validée ; physique V40",
        "detail": "Le modèle V267 calcule déjà une charge de référence pour les essais libres (305 km + deux tours) ; cette charge est propre aux séances et ne constitue pas le carburant de course. Le calcul de course par GP et par voiture reste à raccorder à V117 avec les distances et consommations de course approuvées.",
    },
    {
        "key": "starting_compound", "label": "Pneu de départ",
        "status": "requires_strategy", "source": "Allocation et règles pneus validées",
        "detail": "Le composé de départ doit provenir d'une stratégie explicite ; aucun choix universel n'est imposé.",
    },
    {
        "key": "crew_skill", "label": "Niveau de l'équipe des stands",
        "status": "missing_approved_source", "source": "Aucune table de compétence approuvée raccordée",
        "detail": "Le niveau d'équipe ne reçoit pas automatiquement une valeur neutre non validée.",
    },
    {
        "key": "pace_variation_s", "label": "Variation de rythme",
        "status": "missing_approved_source", "source": "Aucun niveau de dispersion de production validé",
        "detail": "Aucune amplitude aléatoire n'est inventée pour les chronos.",
    },
)

_ROUND_FIELDS = (
    {
        "key": "gp", "label": "Grand Prix",
        "status": "available", "source": "Calendrier officiel V114",
        "detail": "Les 18 manches et leur ordre sont fournis.",
    },
    {
        "key": "lap_length_km", "label": "Longueur du tour (km)",
        "status": "available", "source": "V115 — géométrie simplifiée des 18 circuits",
        "detail": "Longueur géométrique disponible pour chaque circuit ; elle ne définit pas le nombre de tours ni la distance totale de course.",
    },
    {
        "key": "base_lap_time_s", "label": "Chrono neutre de base par tour",
        "status": "available", "source": "V132 — 1 350 portions et ancres de qualification des 18 GP",
        "detail": "Le chrono neutre propre à chaque circuit est calculé par V132. V92 applique ensuite le potentiel moteur/châssis V120 une seule fois ; les attributs pilotes restent traités par le moteur existant. Les vitesses par catégorie V132 restent explicitement provisoires.",
    },
    {
        "key": "race_laps", "label": "Nombre de tours",
        "status": "missing_approved_source", "source": "Format de course validé, table par circuit à intégrer",
        "detail": "Le format autour de 70 tours est connu, mais le nombre exact par circuit n'est pas encore fourni au générateur.",
    },
    {
        "key": "air_temp_c", "label": "Température de l'air",
        "status": "requires_dynamic_source", "source": "Météo de course à raccorder",
        "detail": "La température doit venir de la météo de la course, pas d'une valeur fixe inventée.",
    },
    {
        "key": "track_temp_c", "label": "Température de piste",
        "status": "requires_dynamic_source", "source": "Météo de course à raccorder",
        "detail": "La température doit venir de la météo de la course, pas d'une valeur fixe inventée.",
    },
    {
        "key": "pit_lane_loss_s", "label": "Temps perdu dans la voie des stands",
        "status": "missing_approved_source", "source": "Calibration par circuit non raccordée",
        "detail": "Le temps de voie des stands doit rester distinct du changement de pneus et être fourni par une source par GP.",
    },
    {
        "key": "seed", "label": "Graine de simulation",
        "status": "auto_assignable", "source": "V273 — graines déterministes par saison et par GP",
        "detail": "POST /api/new-game/seeds génère les 18 graines depuis le nom de saison ; toute graine fournie est conservée.",
    },
    {
        "key": "pit_plans", "label": "Stratégie d'arrêts et composés",
        "status": "requires_strategy", "source": "Règles pneus validées ; générateur de stratégie à raccorder",
        "detail": "Les arrêts doivent respecter l'utilisation d'au moins deux types de pneus slick par pilote ; aucune stratégie complète par GP n'est encore produite.",
    },
    {
        "key": "safety_car", "label": "Incidents et Safety Car",
        "status": "requires_dynamic_policy", "source": "Contrat dynamique V127/V128",
        "detail": "La production doit utiliser une source d'incidents et une politique Safety Car dynamique ; une grille d'horaires préprogrammés ne doit pas servir de substitut.",
    },
)


def build_v117_input_manifest_v264() -> dict[str, Any]:
    """Describe every V117 input and count the still-unresolved fields."""
    roster = load_official_roster_v114()
    if len(roster) != 18:
        raise ValueError("V264 requires the official 18-driver roster")
    if len(OFFICIAL_GPS) != 18 or len(set(OFFICIAL_GPS)) != 18:
        raise ValueError("V264 requires the unique validated 18-GP calendar")

    drivers = [
        {"driver": row["driver"], "team": row["team"],
         "fields": [dict(field) for field in _DRIVER_FIELDS]}
        for row in roster
    ]
    geometry = load_simplified_circuit_geometry_v115()
    geometry_by_gp = {item["gp"]: item for item in geometry}
    if set(geometry_by_gp) != set(OFFICIAL_GPS):
        raise ValueError("V264 V115 geometry must cover the official 18-GP calendar exactly")

    base_chronos = build_circuit_base_chrono_by_gp_v275()
    rounds = []
    for gp in OFFICIAL_GPS:
        fields = [dict(field) for field in _ROUND_FIELDS]
        lap_length = next(field for field in fields if field["key"] == "lap_length_km")
        lap_length["value"] = geometry_by_gp[gp]["lap_length_km"]
        lap_length["value_unit"] = "km"
        lap_length["value_scope"] = "geometry_only_not_race_calibration"
        base_chrono = next(field for field in fields if field["key"] == "base_lap_time_s")
        base_chrono["value"] = base_chronos[gp]
        base_chrono["value_unit"] = "s"
        base_chrono["value_scope"] = "neutral_circuit_base_before_v120_vehicle_gain"
        rounds.append({"gp": gp, "fields": fields})
    counts = Counter(
        field["status"]
        for group in drivers + rounds
        for field in group["fields"]
    )
    unresolved = sum(
        count for status, count in counts.items()
        if status not in ("available", "auto_assignable")
    )
    return {
        "schema_version": 1,
        "manifest_version": "V264",
        "contract": "V117",
        "driver_count": len(drivers),
        "team_count": len(OFFICIAL_TEAMS),
        "grand_prix_count": len(rounds),
        "driver_fields": [dict(field) for field in _DRIVER_FIELDS],
        "round_fields": [dict(field) for field in _ROUND_FIELDS],
        "drivers": drivers,
        "rounds": rounds,
        "status_counts": dict(sorted(counts.items())),
        "unresolved_field_instances": unresolved,
        "ready_for_simulation": False,
        "simulation_started": False,
        "generation_policy": "approved_model_sources_only_no_external_vehicle_specs_or_unapproved_defaults",
        "message": (
            "Les chronos neutres des 18 circuits sont maintenant fournis par V132 ; "
            "V92 applique le potentiel V120 une seule fois. Les autres champs "
            "sans source ou règle de production approuvée restent bloquants."
        ),
    }


__all__ = ["build_v117_input_manifest_v264"]
