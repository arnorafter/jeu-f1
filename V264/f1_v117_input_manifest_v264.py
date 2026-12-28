"""V264 — field-level inventory for the strict V117 season input contract.

This module describes required inputs and their source status. It deliberately
does not fabricate lap times, fuel loads, race distances, weather, pit plans,
or crew ratings.
"""
from __future__ import annotations

from collections import Counter
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS, load_official_roster_v114
from V290.verified_race_weather_dataset_v290 import load_verified_race_weather_reference_v290
from V291.verified_pit_lane_transit_dataset_v291 import load_pit_lane_transit_reference_v291
from V293.verified_reference_lap_pit_loss_dataset_v293 import get_reference_lap_candidate_v293
from V292.verified_historical_gross_only_pit_loss_v292 import get_historical_gross_only_pit_loss_v292
from V115.f1_simplified_circuit_geometry_v115 import load_simplified_circuit_geometry_v115
from V272.official_race_distance_reference_v272 import get_official_race_distance_v272
from V275.circuit_base_chrono_binding_v275 import build_circuit_base_chrono_by_gp_v275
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
        "status": "available", "source": "V290 — relevés météo réels de la session Race",
        "detail": "Valeur issue du référentiel V290 vérifié, avec année, nombre d'observations et provenance conservés.",
    },
    {
        "key": "track_temp_c", "label": "Température de piste",
        "status": "available", "source": "V290 — relevés météo réels de la session Race",
        "detail": "Valeur issue du référentiel V290 vérifié, avec année, nombre d'observations et provenance conservés.",
    },
    {
        "key": "pit_lane_loss_s", "label": "Temps perdu dans la voie des stands",
        "status": "missing_approved_source", "source": "Calibration par circuit non raccordée",
        "detail": "V291 conserve les durées de passage observées. V293 apporte pour 16 GP un candidat 2025 calculé par arrêt (perte de tour moins immobilisation) ; c’est une corroboration tierce, non approuvée. Hockenheim 2019 et Nürburgring 2020 restent sans séparation historique de l’immobilisation. Aucun candidat n’est injecté dans V91 : les 18 occurrences restent bloquantes tant que la calibration n’est pas validée.",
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
    weather_by_gp = load_verified_race_weather_reference_v290()
    pit_evidence_by_gp = load_pit_lane_transit_reference_v291()
    rounds = []
    for gp in OFFICIAL_GPS:
        fields = [dict(field) for field in _ROUND_FIELDS]
        weather = weather_by_gp[gp]
        pit_field = next(field for field in fields if field["key"] == "pit_lane_loss_s")
        pit_evidence = pit_evidence_by_gp[gp]
        candidate = get_reference_lap_candidate_v293(gp)
        historical_gross = get_historical_gross_only_pit_loss_v292(gp)
        pit_field["evidence"] = {
            "reference": "V291",
            "status": pit_evidence["status"],
            "reference_year": pit_evidence["season_year"],
            "pit_lane_total_duration_s": pit_evidence["pit_lane_total_duration_s"],
            "pit_lane_transit_s": pit_evidence["pit_lane_transit_s"],
            "pit_stop_stationary_s": pit_evidence["pit_stop_stationary_s"],
            "sample_count": pit_evidence["sample_count"],
            "source": pit_evidence["source"],
            "source_url": pit_evidence["source_url"],
            "semantics": pit_evidence["semantics"],
            "usable_as_pit_lane_loss": False,
            "candidate_crosscheck": ({
                "reference": "V293",
                "reference_year": candidate["season_year"],
                "candidate_pit_lane_loss_s": candidate["median_pit_lane_loss_excluding_stationary_s"],
                "counted_green_stop_count": candidate["counted_green_stop_count"],
                "stationary_available_count": candidate["stationary_available_count"],
                "source": "Reference Lap 2025 event-level stop analysis (Jolpica F1 + OpenF1)",
                "source_url": candidate["source_url"],
                "source_license": "CC BY-NC-SA 4.0; non-commercial use",
                "status": candidate["status"],
                "usable_as_pit_lane_loss": False,
            } if candidate is not None else {
                "reference": "V293",
                "status": "no_2025_event_at_historical_venue",
                "candidate_pit_lane_loss_s": None,
                "usable_as_pit_lane_loss": False,
            }),
            "historical_gross_only": ({
                "reference": "V292",
                "reference_year": historical_gross["season_year"],
                "gross_excess_including_stationary_s": historical_gross["median_gross_excess_including_stationary_s"],
                "official_median_total_pit_passage_s": historical_gross["official_median_total_pit_passage_s"],
                "sample_count": historical_gross["paired_stop_count"],
                "official_pit_stop_sample_count": historical_gross["official_pit_stop_sample_count"],
                "source_url": historical_gross["pit_stop_source_url"],
                "laps_source_url": historical_gross["laps_source_url"],
                "status": historical_gross["status"],
                "usable_as_pit_lane_loss": False,
            } if historical_gross is not None else None),
        }
        for weather_key in ("air_temp_c", "track_temp_c"):
            weather_field = next(field for field in fields if field["key"] == weather_key)
            weather_field["value"] = weather[weather_key]
            weather_field["value_unit"] = "°C"
            weather_field["reference_year"] = weather["season_year"]
            weather_field["session"] = weather["session"]
            weather_field["sample_count"] = weather["sample_count"]
            weather_field["source"] = weather["source"]
            weather_field["source_url"] = weather["source_url"]
            weather_field["aggregation"] = weather["aggregation"]
            weather_field["source_scope"] = weather["source_scope"]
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
        if status not in ("available", "auto_assignable", "optional_no_deployment", "engine_default", "launcher_calculation", "player_input_and_ai_policy", "launcher_strategy_binding")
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
            "Les chronos neutres V132 et les 36 températures météo V290 sont sourcés pour les 18 GP. "
            "V293 fournit 16 candidats 2025 ajustés de l’immobilisation ; les deux manches allemandes historiques "
            "restent sans séparation stationnaire. Aucun candidat n’est injecté dans V91 : les 18 pertes pit lane "
            "restent à valider avant le lancement."
        ),
    }


__all__ = ["build_v117_input_manifest_v264"]
