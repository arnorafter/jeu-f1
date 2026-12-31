"""V312 — contribution decomposition of the V311 18x18 pilot-GP matrix."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from V311.pilot_circuit_chrono_matrix_v311 import build_pilot_circuit_matrix_v311

VERSION = "V312"
ROOT = Path(__file__).resolve().parents[1]

def build_contribution_audit_v312(matrix: dict[str, Any] | None = None) -> dict[str, Any]:
    source = matrix or build_pilot_circuit_matrix_v311()
    rows = source.get("pilot_circuit_chrono_matrix", [])
    traits = source.get("method", {}).get("traits", [])
    drivers = list(dict.fromkeys(row.get("driver") for row in rows))
    circuits = list(dict.fromkeys(row.get("game_gp") for row in rows))
    if len(drivers) != 18 or len(circuits) != 18 or len(rows) != 324 or len(traits) != 6:
        raise ValueError("V312 requires the complete 18-driver x 18-GP x 6-trait V311 matrix")
    driver_trait = {driver: {trait: 0.0 for trait in traits} for driver in drivers}
    circuit_trait = {gp: {trait: 0.0 for trait in traits} for gp in circuits}
    seen = set()
    for row in rows:
        key = (row["driver"], row["game_gp"])
        if key in seen:
            raise ValueError(f"V312 duplicate pilot-GP row: {key}")
        seen.add(key)
        for trait in traits:
            value = row.get("trait_contributions_s", {}).get(trait)
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"V312 missing numeric contribution {trait} for {key}")
            driver_trait[key[0]][trait] += float(value)
            circuit_trait[key[1]][trait] += float(value)
    if len(seen) != 324:
        raise ValueError("V312 pilot-GP matrix is not complete")
    trait_summary = {}
    for trait in traits:
        ranked = sorted(
            ({"driver": d, "value_s": driver_trait[d][trait]} for d in drivers),
            key=lambda item: item["value_s"],
        )
        trait_summary[trait] = {
            "population_net_s": sum(driver_trait[d][trait] for d in drivers),
            "population_absolute_s": sum(abs(driver_trait[d][trait]) for d in drivers),
            "best_driver": ranked[0], "worst_driver": ranked[-1],
            "range_s": ranked[-1]["value_s"] - ranked[0]["value_s"],
            "range_is_additive": False,
        }
    driver_summary = [
        {"driver": d, "trait_contributions_s": driver_trait[d],
         "cumulative_delta_s": sum(driver_trait[d].values())}
        for d in drivers
    ]
    driver_summary.sort(key=lambda item: item["cumulative_delta_s"])
    circuit_summary = [
        {"gp": gp, "trait_contributions_s": circuit_trait[gp],
         "population_net_s": sum(circuit_trait[gp].values())}
        for gp in circuits
    ]
    result = {
        "version": VERSION, "source_version": "V311",
        "objective": "Decompose the current 18-pilot x 18-GP V2 diagnostic without recalibration.",
        "input": {"driver_count": 18, "gp_count": 18, "row_count": len(rows),
                  "coefficients_v2": dict(source["method"]["coefficients_v2"]),
                  "neutral_score": source["method"]["neutral_score"]},
        "invariants": {key: source["method"][key] for key in (
            "event_probability", "driver_affinity_applied", "extra_compensation_applied",
            "average_or_mean_objective_used", "coefficient_sum_constraint_applied",
            "sign_convention")},
        "trait_summary": trait_summary, "circuit_summary": circuit_summary,
        "driver_summary": driver_summary,
        "total_matrix_delta_s": sum(item["cumulative_delta_s"] for item in driver_summary),
        "cumulative_spread_s": source["cumulative_range_s"],
        "best_driver": source["best_pilot"]["driver"],
        "worst_driver": source["worst_pilot"]["driver"],
        "diagnostic_only": True, "coefficients_optimized": False,
        "production_engine_integrated": False,
    }
    return result

def main() -> None:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=str(ROOT / "V312" / "pilot_contribution_audit_v312.json"))
    args = parser.parse_args()
    report = build_contribution_audit_v312()
    Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"version": VERSION, "drivers": report["input"]["driver_count"],
                      "GPs": report["input"]["gp_count"], "spread_s": report["cumulative_spread_s"],
                      "best": report["best_driver"], "worst": report["worst_driver"]}, ensure_ascii=False))

if __name__ == "__main__":
    main()

__all__ = ["VERSION", "build_contribution_audit_v312"]
