"""V140 — inventory of real 2024 qualifying telemetry for per-portion research.

The report was extracted from the two user-provided source archives. It is
strictly an evidence inventory; it does not calibrate or change production.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any

_ARCHIVES = {
    "TELEMETRIE_F1_RESULTATS.zip": "75838d7300ce70f2d9df8c7f91f81635db43925b489dc131535e4e2acfff94de",
    "DONNEES_F1_COMPLETES_RESULTATS.zip": "cf65f98ae2b3612ab066eace5baac57573531b94406449a5737bcf3a2f9a5d10",
}

# circuit, valid dry laps, valid drivers, wet exclusions, weather/sector exclusions,
# geometry status, six (driver, lap, seconds, location samples, car-data samples)
_ROWS = [
    ("Abu Dhabi",165,20,0,0,"rejected_geometry",[(4,15,82.595,323,321),(81,15,82.804,327,317),(55,15,82.824,323,321),(27,16,82.886,323,315),(1,11,82.945,331,321),(16,11,82.980,329,311)]),
    ("Australie",153,19,0,0,"geometry_candidate",[(1,20,75.915,302,284),(55,17,76.185,304,289),(11,21,76.274,303,287),(16,14,76.304,290,287),(4,18,76.315,303,295),(81,17,76.572,307,293)]),
    ("Autriche",202,20,0,0,"geometry_candidate",[(1,17,64.314,255,240),(4,19,64.718,253,249),(81,16,64.786,254,247),(63,17,64.840,256,255),(55,17,64.851,254,249),(44,17,64.903,253,254)]),
    ("Espagne",160,20,0,1,"geometry_candidate",[(4,11,71.383,277,271),(1,11,71.403,280,268),(44,17,71.701,279,274),(63,15,71.703,281,278),(16,11,71.731,273,270),(55,11,71.736,275,268)]),
    ("Brésil",45,17,204,1,"geometry_candidate",[(81,14,85.179,319,310),(63,16,86.307,327,329),(18,15,86.910,332,326),(1,13,87.771,334,333),(30,17,88.130,330,332),(11,12,88.158,328,332)]),
    ("Canada",196,20,42,0,"geometry_candidate",[(63,19,71.742,276,277),(44,19,71.979,274,278),(1,26,72.000,286,273),(4,16,72.201,282,274),(22,16,72.303,278,272),(81,12,72.462,282,270)]),
    ("Chine",165,20,0,2,"geometry_candidate",[(1,17,93.660,360,363),(11,18,93.982,359,360),(14,14,94.148,359,361),(4,14,94.165,361,368),(81,15,94.273,357,367),(16,19,94.289,357,367)]),
    ("Imola",175,20,0,0,"no_tumftm_geometry",[(1,17,74.746,293,278),(81,14,74.820,295,274),(4,18,74.837,293,280),(16,20,74.970,305,298),(55,19,75.233,300,296),(63,17,75.234,300,290)]),
    ("Japon",148,20,0,0,"geometry_candidate",[(1,11,88.197,341,344),(11,11,88.263,345,346),(4,9,88.489,351,339),(55,8,88.682,348,344),(14,11,88.686,346,339),(81,8,88.760,354,345)]),
    ("Mexique",172,20,0,0,"geometry_candidate",[(55,20,75.946,293,291),(1,17,76.171,292,290),(4,14,76.260,289,286),(16,20,76.265,291,293),(63,18,76.356,289,293),(44,15,76.651,292,292)]),
    ("Zandvoort",190,19,0,0,"geometry_warning",[(4,13,69.673,273,257),(1,13,70.029,270,263),(81,15,70.172,279,261),(63,17,70.244,276,265),(11,16,70.416,281,256),(16,23,70.582,283,261)]),
    ("États-Unis (COTA)",179,20,0,2,"pilot_accepted",[(4,13,92.330,363,345),(1,14,92.361,358,353),(55,16,92.652,359,343),(16,17,92.740,357,346),(81,16,92.950,363,347),(63,12,92.974,364,350)]),
    ("Monza",174,20,0,0,"pilot_accepted",[(4,11,79.327,320,306),(81,15,79.436,308,298),(63,17,79.440,318,314),(16,20,79.461,321,315),(55,17,79.467,320,315),(44,17,79.513,318,312)]),
]


def build_qualifying_telemetry_inventory_v140() -> dict[str, Any]:
    circuits = []
    for name, dry_count, driver_count, wet_count, unknown_count, geometry, laps in _ROWS:
        circuits.append({
            "circuit": name,
            "valid_dry_laps": dry_count,
            "drivers_with_valid_dry_lap": driver_count,
            "excluded_wet_laps": wet_count,
            "excluded_weather_or_sector_quality_laps": unknown_count,
            "geometry_status": geometry,
            "selected_laps": [
                {
                    "driver_number": driver,
                    "lap_number": lap,
                    "lap_s": lap_s,
                    "location_samples": location_count,
                    "car_data_samples": car_count,
                }
                for driver, lap, lap_s, location_count, car_count in laps
            ],
        })
    return {
        "audit_version": "V140",
        "scope": "real_2024_qualifying_telemetry_inventory_only",
        "source_archives": [
            {"name": name, "sha256": digest}
            for name, digest in _ARCHIVES.items()
        ],
        "selection_rule": (
            "Fastest valid dry lap per driver, then top six distinct drivers; "
            "pit-out laps excluded; all three sector durations required."
        ),
        "weather_rule": (
            "Weather observations must bracket the lap within 90 seconds; "
            "all observations from 30 seconds before to 30 seconds after the lap "
            "must report rainfall=0."
        ),
        "archive_alias_excluded": {
            "folder": "TELEMETRIE_F1_RESULTATS/qualifications_2024/austin",
            "actual_session": "Miami GP, not Austin/COTA",
            "replacement": "DONNEES_F1_COMPLETES/2024/austin/qualifying",
        },
        "circuit_count": len(circuits),
        "selected_lap_count": sum(len(row["selected_laps"]) for row in circuits),
        "valid_dry_lap_count": sum(row["valid_dry_laps"] for row in circuits),
        "excluded_wet_lap_count": sum(row["excluded_wet_laps"] for row in circuits),
        "excluded_weather_or_sector_quality_lap_count": sum(
            row["excluded_weather_or_sector_quality_laps"] for row in circuits
        ),
        "selected_laps_with_200_or_more_location_samples": sum(
            lap["location_samples"] >= 200 for row in circuits for lap in row["selected_laps"]
        ),
        "selected_laps_with_200_or_more_car_data_samples": sum(
            lap["car_data_samples"] >= 200 for row in circuits for lap in row["selected_laps"]
        ),
        "circuits": circuits,
        "interpretation": {
            "coverage": "13 circuits × six distinct drivers = 78 selected dry laps with at least 200 location and 200 car_data samples each.",
            "brazil": "Only 45 valid dry laps remain; 204 wet laps are excluded. This circuit has lower dry sample diversity.",
            "geometry": "Abu Dhabi is rejected by the existing geometry quality gate; Imola has no TUMFTM centerline; Zandvoort remains a geometry warning. Other rows are candidates, not approved layouts.",
            "not_yet_calibrated": "This is a lap-selection and telemetry-coverage audit, not a GPS-to-portion speed calibration.",
            "production": "No V132 provisional speeds, engine/chassis values, game rules or production chronos are changed.",
        },
    }


__all__ = ["build_qualifying_telemetry_inventory_v140"]
