"""Build the 18-circuit x six-feature exposure matrix without calculating seconds."""
from __future__ import annotations
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS

VERSION = "V310"
INPUTS = {
    "V174": ROOT / "V174" / "telemetry_exposure_diagnostic_v174.json",
    "V309": ROOT / "V309" / "missing_circuit_exposures_v309.json",
    "V308": ROOT / "V308" / "historical_german_exposures_v308.json",
}
V174_NAME_MAP = {
    "Abu Dhabi": "Abu Dhabi",
    "Austin / COTA": "États-Unis",
    "Austria": "Autriche",
    "Barcelona": "Espagne",
    "Canada": "Canada",
    "Imola": "Imola",
    "Japan / Suzuka": "Japon",
    "Monza": "Monza",
    "Bahrain": "Bahreïn",
    "Silverstone": "Silverstone",
    "Spa-Francorchamps": "Belgique",
}
FEATURES = {
    "FP": ("strong_braking", "strong_braking_events_per_lap", "strong_braking_m_per_lap"),
    "FM": ("medium_braking", "medium_braking_events_per_lap", "medium_braking_m_per_lap"),
    "VR": ("fast_corner", "fast_corner_events_per_lap", "fast_corner_m_per_lap"),
    "VL": ("slow_corner", "slow_corner_events_per_lap", "slow_corner_m_per_lap"),
    "AP": ("accel_after_slow_corner", "accel_after_slow_corner_events_per_lap", "accel_after_slow_corner_m_per_lap"),
    "AM": ("accel_after_fast_corner", "accel_after_fast_corner_events_per_lap", "accel_after_fast_corner_m_per_lap"),
}


def _read(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _features_from_v174(row: dict[str, Any]) -> dict[str, Any]:
    return {
        code: {"events_per_lap": float(row[code + "_events_per_lap"]),
               "distance_m_per_lap": float(row[code + "_m_per_lap"])}
        for code in FEATURES
    }


def _features_from_v309_v308(row: dict[str, Any]) -> dict[str, Any]:
    return {
        code: {"events_per_lap": float(row[event_key]), "distance_m_per_lap": float(row[distance_key])}
        for code, (_, event_key, distance_key) in FEATURES.items()
    }


def build_exposure_matrix_v310() -> dict[str, Any]:
    v174, v309, v308 = (_read(INPUTS[key]) for key in ("V174", "V309", "V308"))
    rows: dict[str, dict[str, Any]] = {}

    for source_row in v174["circuits"]:
        gp = V174_NAME_MAP.get(source_row["circuit"])
        if gp is None or gp in rows:
            raise ValueError(f"V310 unexpected or duplicate V174 circuit mapping: {source_row['circuit']}")
        rows[gp] = {
            "official_gp": gp, "source_version": "V174", "source_report": "V174/telemetry_exposure_diagnostic_v174.json",
            "source": source_row["source"], "source_year": 2024,
            "laps": int(source_row["laps"]), "drivers": int(source_row["drivers"]),
            "reference_length_m": float(source_row["reference_length_m"]),
            "median_valid_distance_m": float(source_row["median_valid_distance_m"]),
            "median_coverage_pct": float(source_row["median_coverage_pct"]),
            "weather_status": source_row["weather_status"],
            "wet_laps_excluded": int(source_row["wet_laps_excluded"]),
            "features": _features_from_v174(source_row),
            "slow_corner_exit_opportunities_per_lap": float(source_row["AP_slow_corner_exit_opportunities_per_lap"]),
            "quality_gate_v181": None,
            "source_specific_sampling_adapter": None,
        }

    for source_row in v309["circuits"]:
        gp = source_row["official_gp"]
        if gp in rows:
            raise ValueError(f"V310 duplicate official circuit from V309: {gp}")
        rows[gp] = {
            "official_gp": gp, "source_version": "V309", "source_report": "V309/missing_circuit_exposures_v309.json",
            "source": source_row["source"], "source_year": 2024,
            "laps": int(source_row["laps"]), "drivers": int(source_row["drivers"]),
            "reference_length_m": float(source_row["reference_length_m"]),
            "median_valid_distance_m": float(source_row["median_valid_distance_m"]),
            "median_coverage_pct": float(source_row["median_coverage_pct"]),
            "weather_status": source_row["weather_status"],
            "wet_laps_excluded": int(source_row["wet_laps_excluded"]),
            "features": _features_from_v309_v308(source_row),
            "slow_corner_exit_opportunities_per_lap": float(source_row["slow_corner_exit_opportunities_per_lap"]),
            "quality_gate_v181": source_row["quality_gate_v181"],
            "source_specific_sampling_adapter": None,
        }

    for source_row in v308["circuits"]:
        gp = source_row["official_gp"]
        if gp in rows:
            raise ValueError(f"V310 duplicate official circuit from V308: {gp}")
        session_year = int(str(source_row["source_session"]["date"])[0:4])
        rows[gp] = {
            "official_gp": gp, "source_version": "V308", "source_report": "V308/historical_german_exposures_v308.json",
            "source": source_row["source"], "source_year": session_year,
            "laps": int(source_row["laps"]), "drivers": int(source_row["drivers"]),
            "reference_length_m": float(source_row["reference_length_m"]),
            "median_valid_distance_m": float(source_row["median_valid_distance_m"]),
            "median_coverage_pct": float(source_row["median_coverage_pct"]),
            "weather_status": "verified_dry_selected_laps",
            "wet_laps_excluded": int(source_row["weather_audit"]["wet_laps_excluded"]),
            "features": _features_from_v309_v308(source_row),
            "slow_corner_exit_opportunities_per_lap": float(source_row["slow_corner_exit_opportunities_per_lap"]),
            "quality_gate_v181": {k: v for k, v in source_row["quality_gate_v181"].items() if k != "lap_checks"},
            "source_specific_sampling_adapter": {
                "minimum_sample_interval_s": source_row["sampling_adapter"]["minimum_sample_interval_s"],
                "maximum_sample_interval_s": source_row["sampling_adapter"]["maximum_sample_interval_s"],
                "coordinate_path_ratio_gate": source_row["sampling_adapter"]["coordinate_path_ratio_gate"],
                "coordinate_path_rejected_lap_count": len(source_row["coordinate_path_rejected_laps"]),
            },
        }

    missing = [gp for gp in OFFICIAL_GPS if gp not in rows]
    unexpected = [gp for gp in rows if gp not in OFFICIAL_GPS]
    if missing or unexpected or len(rows) != 18:
        raise ValueError(f"V310 exact calendar mismatch: missing={missing}, unexpected={unexpected}")

    ordered = [rows[gp] for gp in OFFICIAL_GPS]
    for row in ordered:
        if row["laps"] <= 0 or row["drivers"] <= 0 or row["median_coverage_pct"] < 65:
            raise ValueError(f"V310 insufficient exposure coverage for {row['official_gp']}")
        for code in FEATURES:
            feature = row["features"][code]
            if feature["events_per_lap"] < 0 or feature["distance_m_per_lap"] < 0:
                raise ValueError(f"V310 negative feature exposure: {row['official_gp']} {code}")

    version_counts = {version: sum(row["source_version"] == version for row in ordered) for version in ("V174", "V309", "V308")}
    if version_counts != {"V174": 11, "V309": 5, "V308": 2}:
        raise ValueError(f"V310 source version coverage mismatch: {version_counts}")
    return {
        "version": VERSION,
        "matrix_kind": "18 official circuits x 6 telemetry exposure features; event counts and classified distance per lap",
        "official_circuit_count": 18,
        "covered_circuit_count": len(ordered),
        "missing_official_circuits": [],
        "source_version_counts": version_counts,
        "circuits": ordered,
        "feature_mapping": {code: name for code, (name, _, _) in FEATURES.items()},
        "limitations": [
            "This is a circuit-by-feature exposure matrix, not the 18-pilot by 18-circuit chrono-delta matrix.",
            "AP/AM event detection remains diagnostic; V178 found low AP capture and V308 records zero AP events at Nürburgring.",
            "Bahrain weather is unverified and Spa-Francorchamps weather is mixed and not filterable in V174.",
            "Hockenheim and Nürburgring use historical FastF1-derived data and a source-specific 50ms lower sample-interval gate.",
            "No V2 coefficient has been applied; no seconds per pilot or per GP have been calculated.",
        ],
        "pilot_circuit_chrono_matrix_reproduced": False,
        "v2_0_199_seconds_per_gp_reproduced": False,
        "production_coefficients_changed": False,
        "pilot_seconds_calculated": False,
        "game_driver_scores_used": False,
    }


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=str(ROOT / "V310" / "18_circuit_exposure_matrix_v310.json"))
    args = parser.parse_args()
    report = build_exposure_matrix_v310()
    Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"version": report["version"], "coverage": f"{report['covered_circuit_count']}/18",
                      "source_versions": report["source_version_counts"]}, ensure_ascii=False))

if __name__ == "__main__":
    main()
