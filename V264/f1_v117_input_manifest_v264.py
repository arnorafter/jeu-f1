"""V264 — field-level inventory for the strict V117 season input contract.

This module describes required inputs and their source status. It deliberately
does not fabricate lap times, fuel loads, race distances, weather, pit plans,
or crew ratings.
"""
from __future__ import annotations

from collections import Counter
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS, load_official_roster_v114
from V272.official_race_distance_reference_v272 import get_official_race_distance_v272, calculate_race_fuel_reference_kg_v272


_DRIVER_FIELDS = (
    {
        "key": "driver", "label": "Pilote officiel",
        "status": "available", "source": "Roster officiel V114/V53",
        "detail": "Identité du pilote fournie par le roster officiel.",
    },
    {
        "key": "base_lap_time_s", "label": "Chrono de base par tour",
        "status": "missing_approved_source", "source": "V132 / V152 — références exploratoires",
        "detail": "Les chronos de 16 circuits restent fondés sur des vitesses provisoires ; aucune conversion approuvée des notes pilote en secondes n'est gelée pour produire les 18 chronos individuels.",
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
        "key": "circuit_length_official_km", "label": "Longueur officielle du circuit (km)",
        "status": "available", "source": "V272 — dernière fiche F1/FIA disponible pour le tracé",
        "detail": "Longueur officielle du tracé de référence, conservée séparément de la géométrie simplifiée V115.",
    },
    {
        "key": "race_laps", "label": "Nombre de tours",
        "status": "available", "source": "V272 — dernières courses F1 réellement disputées sur chaque tracé",
        "detail": "Nombre de tours documenté pour chacun des 18 GP ; pour les circuits absents du calendrier récent, dernière édition réellement disputée sur le tracé.",
    },
    {
        "key": "race_distance_km", "label": "Distance officielle de course (km)",
        "status": "available", "source": "V272 — données officielles F1/FIA par édition de circuit",
        "detail": "Distance publiée pour la dernière course réellement disputée sur ce tracé ; distincte de la longueur géométrique arrondie multipliée par les tours.",
    },
    {
        "key": "fuel_reference_kg_normal_dry", "label": "Carburant de référence V40 (kg)",
        "status": "available", "source": "V272 — calcul V40 avec distance officielle, mode Normal et marge de deux tours",
        "detail": "Référence neutre de dimensionnement uniquement ; la charge réelle de course dépendra du mode moteur, de la météo et des choix de stratégie.",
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
        "status": "auto_assignable", "source": "V265 — graines déterministes par saison et par GP",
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
    rounds = []
    for gp in OFFICIAL_GPS:
        reference = get_official_race_distance_v272(gp)
        fields = [dict(field) for field in _ROUND_FIELDS]
        for field in fields:
            if field["key"] == "circuit_length_official_km":
                field["value"] = reference["circuit_length_km"]
            elif field["key"] == "race_laps":
                field["value"] = reference["race_laps"]
            elif field["key"] == "race_distance_km":
                field["value"] = reference["race_distance_km"]
            elif field["key"] == "fuel_reference_kg_normal_dry":
                field["value"] = calculate_race_fuel_reference_kg_v272(gp)["fuel_reference_kg"]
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
        "generation_policy": "explicit_sources_only_no_unapproved_defaults",
        "message": (
            "Le contrat V117 est maintenant détaillé champ par champ. "
            "Les données disponibles sont identifiées ; les champs sans source "
            "approuvée restent bloquants et ne sont pas remplis automatiquement."
        ),
    }


__all__ = ["build_v117_input_manifest_v264"]
