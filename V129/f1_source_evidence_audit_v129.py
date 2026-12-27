"""V129 — inventory of circuit, chrono and race-input evidence.

Historical telemetry is reference material only. This audit distinguishes
existing sources and working prototypes from components still in development.
"""
from __future__ import annotations
from typing import Any

from V115.f1_simplified_circuit_geometry_v115 import load_simplified_circuit_geometry_v115
from V120.f1_car_potential_generator_v120 import build_car_potential_matrix_v120
from V123.f1_historical_race_reference_v123 import load_race_reference_v123
from V130.f1_circuit_base_chrono_v130 import load_base_chrono_reference_v130

PORTION_COUNTS = {
    "Abu Dhabi":112, "Mexico":82, "Canada":60, "Brazil":78, "Australia":88,
    "Silverstone":84, "Monza":42, "Imola":14, "Espagne":72, "Autriche":58,
    "Hockenheim":74, "Nürburgring":82, "Zandvoort":70, "Japon":96,
    "Belgique":88, "Bahreïn":86, "États-Unis":98, "Chine":66,
}
GEOMETRY_QUALITY = {
    "Abu Dhabi":("layout_mismatch_review","Centreline 5 546,6 m vs référence 5 281 m (+5,03 %)."),
    "Zandvoort":("layout_version_review","Centreline 4 316,5 m vs référence 4 259 m (+1,35 %)."),
    "Imola":("coarse_geojson","Géométrie GeoJSON de 84 points ; 14 portions, précision limitée pour freinage/courbure."),
}


def _category(key: str, label: str, status: str, source: str, detail: str) -> dict[str, str]:
    return {"key":key,"label":label,"status":status,"source":source,"detail":detail}


def build_source_evidence_audit_v129(*, race_reference:dict[str,Any]|None=None,
    geometry:list[dict[str,Any]]|None=None, car_potential:list[dict[str,Any]]|None=None)->dict[str,Any]:
    reference=race_reference if race_reference is not None else load_race_reference_v123()
    circuits=geometry if geometry is not None else list(load_simplified_circuit_geometry_v115())
    potential=car_potential if car_potential is not None else list(build_car_potential_matrix_v120())
    base_reference=load_base_chrono_reference_v130()
    gp_rows=reference.get("grand_prix",[])
    if not isinstance(gp_rows,list) or len(gp_rows)!=18:
        raise ValueError("V129 requires the complete 18-GP historical reference index")
    if len(circuits)!=18 or len(potential)!=108:
        raise ValueError("V129 requires 18 circuit profiles and 108 approved car-potential cells")
    if any(not isinstance(row,dict) for row in gp_rows):
        raise ValueError("V129 historical GP reference index is malformed")
    by_gp={row.get("gp"):row for row in gp_rows}
    if len(by_gp)!=18 or set(PORTION_COUNTS)!=set(by_gp) or sum(PORTION_COUNTS.values())!=1350:
        raise ValueError("V129 detailed portion inventory does not match the 18-GP calendar")

    per_gp=[]
    for circuit in circuits:
        gp=circuit.get("gp")
        if gp not in by_gp: raise ValueError(f"V129 geometry GP is absent from historical index: {gp!r}")
        ref=by_gp[gp]; sessions=ref.get("sessions",[])
        quality_status,quality_detail=GEOMETRY_QUALITY.get(gp,("detailed_candidate_geometry","Portions géométriques classées et longueurs/rayons estimés disponibles."))
        per_gp.append({
            "gp":gp,
            "geometry":{"lap_length_km":circuit.get("lap_length_km"),"status":quality_status,
                "portion_count":PORTION_COUNTS[gp],"usage":"detailed_portion_geometry_available_quality_caveats_preserved",
                "quality_detail":quality_detail},
            "historical_reference":{"status":ref.get("status"),"race_session_count":ref.get("race_session_count",0),
                "valid_lap_observations":ref.get("valid_lap_observations",0),"median_lap_s":ref.get("median_lap_s"),
                "observed_race_laps_median":ref.get("observed_race_laps_median"),"stint_count":ref.get("stint_count",0),
                "pit_stop_observations":ref.get("pit_stop_observations",0),
                "weather_observations":sum(int(s.get("weather_observations",0) or 0) for s in sessions if isinstance(s,dict)),
                "usage":"historical_reference_only"}
        })

    matched=int(reference.get("matched_gp_count",0)); unmatched=list(reference.get("unmatched_gps",[]))
    session_count=int(reference.get("race_session_count",0))
    categories=[
        _category("roster_calendar","Roster et calendrier","available","V53 / V114","18 pilotes, 6 écuries et calendrier de 18 GP validés."),
        _category("circuit_geometry","Géométrie et portions des circuits","available",
            "Geometrie_portions_F1_v2_audit_et_segments.xlsx / V67-V68 / V115",
            "18 circuits et 1 350 portions successives avec catégorie, longueur, rayon estimé et points début/fin. Réserves conservées pour Abu Dhabi (+5,03 %), Zandvoort (+1,35 %) et Imola (GeoJSON grossier)."),
        _category("car_potential","Potentiel moteur et châssis","available","Classeur figé approuvé / V120","108 cellules approuvées (18 GP × 6 équipes), calcul statique uniquement."),
        _category("historical_pace_reference","Chronos historiques descriptifs","reference_only","OpenF1 2024 / V123",f"{matched}/18 GP couverts sur {session_count} courses principales ; ces chronos restent des références, pas des résultats de partie."),
        _category("base_pace","Chrono de base par portions","in_development","Méthode utilisateur / V130 / V131",
            "V130/V132 fournissent 18 bases ancrées au meilleur temps de référence de qualification moins 1,000 s. Les 16 autres circuits utilisent leurs références 2024 ; Hockenheim utilise le meilleur Q2 2019 (1:12.149) et Nürburgring le meilleur Q2 2020 (1:25.390), sources officielles F1. Ces ancres historiques sont limitées au chrono de base de leur circuit. V120 applique séparément la correction moteur/châssis. La ventilation utilise encore des vitesses provisoires ; la calibration physique reste à poursuivre."),
        _category("race_distance","Distance et nombre de tours du jeu","in_development","Règle de format validée / moteur de saison","Format de course défini autour de 70 tours ; intégration automatique et adaptation au calendrier en cours."),
        _category("fuel","Carburant et consommation","in_development","Règle validée / moteur de course","Charge automatique avec choix de marge d'un ou deux tours supplémentaires ; calcul dynamique de consommation et raccordement course en développement."),
        _category("settings","Optima des huit réglages","in_development","Contrat des réglages validé","Huit paramètres officiels ; optimum par GP et saison, plages communiquées par les ingénieurs après essais. Génération et intégration en développement."),
        _category("tyre_strategy","Pneus et stratégie","in_development","Règles validées / V94 / V123","Allocations et règles d'utilisation validées ; usure, dégradation et stratégie dynamique intégrées progressivement."),
        _category("pit_loss","Perte de temps aux stands","in_development","Règle de séparation voie des stands / changement pneus","Le temps de voie des stands reste séparé du changement de pneus ; profils et calibration par GP en développement."),
        _category("weather","Météo de course","in_development_randomized","Moteur météo / saison","Conditions évolutives générées dynamiquement et aléatoirement ; les médianes 2024 restent des références de contrôle, pas un calendrier météo rejoué."),
        _category("incident_policy","Incidents et Safety Car dynamiques","in_development_randomized","Contrat V127 / pont V128","Incidents et décisions Safety Car générés aléatoirement pendant la simulation. Aucune Safety Car historique ni aucun tour prédéfini ne sera rejoué."),
    ]
    development=[x["key"] for x in categories if x["status"].startswith("in_development")]
    missing=[x["key"] for x in categories if x["status"]=="missing"]
    return {
        "audit_version":"V129","source_year":reference.get("source_year"),
        "historical_reference":{"source":reference.get("source"),"source_archive":reference.get("source_archive"),
            "game_gp_count":int(reference.get("game_gp_count",18)),"matched_gp_count":matched,
            "unmatched_gps":unmatched,"race_session_count":session_count,"usage_policy":"historical_reference_only"},
        "portion_geometry":{"circuit_count":18,"portion_count":1350,"categories":["straight","fast","medium","slow"],
            "overlay_exposures":["braking","traction"],"overlay_policy":"braking_and_traction_are_not_additional_physical_segments",
            "source_status":"detailed_candidate_geometry_with_quality_caveats"},
        "base_chrono":{"generator_version":"V130/V132","official_circuit_count":18,
            "integrated_geometry_circuit_count":18,
            "anchored_circuit_count":len(base_reference.get("circuits",{})),
            "unanchored_circuit_count":len(base_reference.get("missing_circuits",[])),
            "unanchored_circuits":list(base_reference.get("missing_circuits",[])),
            "perfect_car_offset_s":base_reference["method"]["perfect_car_offset_s"],
            "segment_speed_reference_status":base_reference["method"].get("segment_speed_reference_status"),
            "status":"working_prototype_with_provisional_segment_distribution"},
        "car_potential":{"cell_count":len(potential),"status":"approved_static_engine_chassis_only"},
        "categories":categories,"grand_prix":per_gp,
        "production_generation":{"ready":False,"generated":False,"simulation_started":False,
            "blocked_categories":missing,"development_categories":development,
            "reason":"remaining_race_components_are_still_in_development",
            "policy":"no_historical_replay_no_unapproved_defaults"},
        "usage_policy":"historical_reference_only_no_game_input_generation",
    }


__all__=["build_source_evidence_audit_v129"]
