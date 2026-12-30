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
from V275.circuit_base_chrono_binding_v275 import build_circuit_base_chrono_by_gp_v275
from V320.pit_lane_loss_calibration_v320 import get_pit_lane_loss_v320
from V94.f1_tyre_strategy_v94 import (
    WEEKEND_SLICK_SETS_V94, PRACTICE_SLICK_SETS_V94,
    RACE_SLICK_SETS_PER_DRIVER_V94,
    WEEKEND_INTERMEDIATE_SETS_PER_DRIVER_V94, WEEKEND_WET_SETS_PER_DRIVER_V94,
)


_DRIVER_FIELDS = (
    {
        "key": "driver", "label": "Pilote officiel",
        "status": "available", "source": "Roster officiel V114/V53",
        "detail": "Identité du pilote fournie par le roster officiel.",
    },
    {
        "key": "initial_fuel_kg", "label": "Carburant initial",
        "status": "launcher_calculation", "source": "V282 — consommation V40 en Performance, note tactics V51, nombre de tours V272 et réserve validée de deux tours",
        "detail": "V119 calcule automatiquement le carburant de course manquant par pilote et par GP : consommation V40 en mode Performance, corrigée de 1 % par point de la note tactics au-dessus ou en dessous de 75, puis deux tours de réserve. Les charges explicitement fournies restent inchangées.",
    },
    {
        "key": "starting_compound", "label": "Pneu de départ",
        "status": "player_input_and_ai_policy",
        "source": "V285/V286 pour les 3 pilotes joueur ; V287 pour les 15 pilotes adverses ; validation V284/V94",
        "detail": "Les 54 choix joueur sont saisis explicitement par GP et pilote ; V287 produit les 270 choix adverses depuis les attributs publics et les tours V272. V286 lie les 324 décisions aux plans, puis V284/V94 les valide. Le lanceur exige le payload joueur complet ; aucune stratégie universelle n'est imposée.",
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
    {
        "key": "weekend_tyre_inventory", "label": "Inventaire pneus du week-end",
        "status": "available", "source": "V94 — règle d'allocation pneus validée",
        "value": {
            "slick_total": WEEKEND_SLICK_SETS_V94,
            "slick_practice_reserved": PRACTICE_SLICK_SETS_V94,
            "slick_race_available": RACE_SLICK_SETS_PER_DRIVER_V94,
            "intermediate": WEEKEND_INTERMEDIATE_SETS_PER_DRIVER_V94,
            "wet": WEEKEND_WET_SETS_PER_DRIVER_V94,
        },
        "value_unit": "sets_per_driver",
        "value_scope": "weekend_inventory_not_physics_availability",
        "detail": "Chaque pilote dispose de 6 trains slicks, 3 intermédiaires et 3 pluie ; 2 slicks sont réservés aux essais. Les trains intermédiaires/pluie sont inventoriés mais leur physique n'est pas encore intégrée à V91.",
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
        "status": "available", "source": "V272 — dernière édition réelle de F1 disputée sur chaque tracé",
        "detail": "Nombre de tours par GP repris du référentiel de course documenté V272 ; la distance publiée et l'année de référence sont conservées séparément.",
    },
    {
        "key": "air_temp_c", "label": "Température de l'air",
        "status": "launcher_weather_binding", "source": "V292/V293 — météo de jeu procédurale déterministe",
        "detail": "V293 génère une timeline météo déterministe par GP à partir de la graine V273 et du profil climatique V292 ; la température du premier tour alimente le contrat Weather statique de V91. Les valeurs explicites du payload restent prioritaires. Le mode V293 est sec uniquement ; les scénarios pluvieux utilisent séparément V295/V296 avec intensité explicite.",
    },
    {
        "key": "track_temp_c", "label": "Température de piste",
        "status": "launcher_weather_binding", "source": "V292/V293 — météo de jeu procédurale déterministe",
        "detail": "V293 génère une timeline météo déterministe par GP à partir de la graine V273 et du profil climatique V292 ; la température du premier tour alimente le contrat Weather statique de V91. Les valeurs explicites du payload restent prioritaires. Le mode V293 est sec uniquement ; les scénarios pluvieux utilisent séparément V295/V296 avec intensité explicite.",
    },
    {
        "key": "pit_lane_loss_s", "label": "Temps perdu dans la voie des stands",
        "status": "launcher_calculation", "source": "V320 — calibration circuit par circuit depuis références publiques de pit loss",
        "detail": "V320 fournit une valeur de jeu par GP en secondes, hors immobilisation pour changement des pneus. Le lanceur V117 l’utilise uniquement si le payload omet ce champ ; une valeur explicite reste prioritaire. V91 ajoute ensuite séparément le temps réel de changement des pneus.",
    },
    {
        "key": "seed", "label": "Graine de simulation",
        "status": "auto_assignable", "source": "V273 — graines déterministes par saison et par GP",
        "detail": "POST /api/new-game/seeds génère les 18 graines depuis le nom de saison ; toute graine fournie est conservée.",
    },
    {
        "key": "pit_plans", "label": "Stratégie d'arrêts et composés",
        "status": "launcher_strategy_binding",
        "source": "V285/V287 → V286 → V284/V94 → plans V117/V119",
        "detail": "Pour chaque GP, V285 valide les 3 stratégies explicites du joueur et V287 fournit les 15 stratégies IA ; V286 convertit les 18 décisions en composés et objets PitPlanV91, puis V284/V94 contrôle les règles et le stock. Le lancement reste conditionné à la saisie complète des 54 choix joueur.",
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

    base_chronos = build_circuit_base_chrono_by_gp_v275()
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
        base_chrono = next(field for field in fields if field["key"] == "base_lap_time_s")
        base_chrono["value"] = base_chronos[gp]
        base_chrono["value_unit"] = "s"
        base_chrono["value_scope"] = "neutral_circuit_base_before_v120_vehicle_gain"
        pit_lane = next(field for field in fields if field["key"] == "pit_lane_loss_s")
        pit_lane.update(get_pit_lane_loss_v320(gp))
        pit_lane["value"] = pit_lane["pit_lane_loss_s"]
        pit_lane["status"] = "launcher_calculation"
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
        if status not in ("available", "auto_assignable", "optional_no_deployment", "engine_default", "launcher_calculation", "player_input_and_ai_policy", "launcher_strategy_binding", "launcher_weather_binding", "launcher_calculation")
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
        "resolved_strategy_field_instances": counts.get("player_input_and_ai_policy", 0) + counts.get("launcher_strategy_binding", 0),
        "ready_for_simulation": False,
        "simulation_started": False,
        "generation_policy": "explicit_sources_only_no_unapproved_defaults",
        "message": (
            "Les chronos neutres des 18 circuits sont fournis par V132 ; V292/V293 génèrent "
            "les températures de course de manière déterministe à partir des graines V273. "
            "V320 fournit les 18 pertes de voie des stands, distinctes du changement des pneus."
        ),
    }


__all__ = ["build_v117_input_manifest_v264"]
