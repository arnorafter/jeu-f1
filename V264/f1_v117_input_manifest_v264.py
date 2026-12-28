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
from V272.official_race_distance_reference_v272 import get_official_race_distance_v272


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
        "status": "launcher_calculation", "source": "V282 — consommation V40 en Performance, note tactics V51, nombre de tours V272 et réserve validée de deux tours",
        "detail": "V119 calcule automatiquement le carburant de course manquant par pilote et par GP : consommation V40 en mode Performance, corrigée de 1 % par point de la note tactics au-dessus ou en dessous de 75, puis deux tours de réserve. Les charges explicitement fournies restent inchangées.",
    },
    {
        "key": "starting_compound", "label": "Pneu de départ",
        "status": "requires_strategy", "source": "Allocation et règles pneus validées",
        "detail": "Le composé de départ doit provenir d'une stratégie explicite ; aucun choix universel n'est imposé.",
    },
    {
        "key": "crew_skill", "label": "Niveau de l'équipe des stands",
        "status": "engine_default", "source": "V91 RaceCarV91.__dataclass_fields__['crew_skill'].default",
        "value": 70, "value_unit": "points", "value_scope": "existing_engine_default_when_input_omitted",
        "detail": "Le moteur V91 définit déjà 70 comme valeur par défaut. V117 la reprend uniquement si le champ est omis ; toute valeur explicite reste prioritaire.",
    },
    {
        "key": "pace_variation_s", "label": "Variation de rythme",
        "status": "engine_default", "source": "V91 RaceCarV91.__dataclass_fields__['pace_variation_s'].default",
        "value": 0.0, "value_unit": "s", "value_scope": "existing_engine_default_when_input_omitted",
        "detail": "Le moteur V91 définit déjà 0.0 s comme valeur par défaut. V117 la reprend uniquement si le champ est omis ; toute valeur explicite reste prioritaire.",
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
        "key": "race_laps", "label": "Nombre de tours",
        "status": "available", "source": "V272 — dernière édition réelle de F1 disputée sur chaque tracé",
        "detail": "Nombre de tours par GP repris du référentiel de course documenté V272 ; la distance publiée et l'année de référence sont conservées séparément.",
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
        "key": "safety_car", "label": "Déploiement éventuel de la Safety Car",
        "status": "optional_no_deployment", "source": "Contrat V117/V98 — safety_car accepte explicitement null",
        "detail": "Aucun déploiement n'est requis si aucun incident ne déclenche la Safety Car : V117 accepte safety_car=null. Si un déploiement est fourni, ses tours doivent provenir d'une politique d'incidents dynamique ; aucun horaire fixe n'est inventé.",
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

    rounds = []
    for gp in OFFICIAL_GPS:
        fields = [dict(field) for field in _ROUND_FIELDS]
        official_distance = get_official_race_distance_v272(gp)
        laps_field = next(field for field in fields if field["key"] == "race_laps")
        laps_field["value"] = official_distance["race_laps"]
        laps_field["value_unit"] = "laps"
        laps_field["reference_race_distance_km"] = official_distance["race_distance_km"]
        laps_field["reference_year"] = official_distance["reference_year"]
        laps_field["source_url"] = official_distance["source_url"]
        laps_field["source_policy"] = official_distance["source_policy"]
        lap_length = next(field for field in fields if field["key"] == "lap_length_km")
        lap_length["value"] = geometry_by_gp[gp]["lap_length_km"]
        lap_length["value_unit"] = "km"
        lap_length["value_scope"] = "geometry_only_not_race_calibration"
        rounds.append({"gp": gp, "fields": fields})
    counts = Counter(
        field["status"]
        for group in drivers + rounds
        for field in group["fields"]
    )
    unresolved = sum(
        count for status, count in counts.items()
        if status not in ("available", "auto_assignable", "optional_no_deployment", "engine_default", "launcher_calculation")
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
