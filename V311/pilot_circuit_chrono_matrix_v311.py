"""V311 — diagnostic 18-pilot x 18-GP natural chrono matrix using V2."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V304.driver_chronometric_v2_v304 import CHRONO_TRAITS, COEFFICIENTS_V2, DRIVER_SCORES_V2, NEUTRAL_SCORE

VERSION = "V311"
ROOT = Path(__file__).resolve().parents[1]
EXPOSURE_PATH = ROOT / "V310" / "18_circuit_exposure_matrix_v310.json"

def build_pilot_circuit_matrix_v311(exposure: dict[str, Any] | None = None) -> dict[str, Any]:
    """Apply every observed feature event at 100%; sum natural per-GP effects per pilot."""
    if exposure is None:
        exposure = json.loads(EXPOSURE_PATH.read_text(encoding="utf-8"))
    if exposure.get("version") != "V310" or exposure.get("covered_circuit_count") != 18:
        raise ValueError("V311 requires the complete V310 18-circuit exposure matrix")
    circuits = exposure.get("circuits", [])
    if [row.get("official_gp") for row in circuits] != list(OFFICIAL_GPS):
        raise ValueError("V311 circuit order must match the exact official 18-GP calendar")
    if len(DRIVER_SCORES_V2) != 18:
        raise ValueError("V311 requires exactly 18 official game-driver profiles")
    if abs(sum(COEFFICIENTS_V2.values()) - 0.009) > 1e-12:
        raise ValueError("V311 V2 working coefficient set changed unexpectedly")
    matrix, cumulative_by_pilot = [], []
    for driver, scores in DRIVER_SCORES_V2.items():
        cumulative = 0.0
        for circuit in circuits:
            features = circuit.get("features", {})
            contributions, exposures = {}, {}
            for trait in CHRONO_TRAITS:
                score = scores[trait]
                event_count = features.get(trait, {}).get("events_per_lap")
                if isinstance(event_count, bool) or not isinstance(event_count, (int, float)) or event_count < 0:
                    raise ValueError(f"V311 invalid {trait} event exposure at {circuit['official_gp']}")
                exposures[trait] = float(event_count)
                contributions[trait] = (NEUTRAL_SCORE - score) * COEFFICIENTS_V2[trait] * float(event_count)
            gp_delta = sum(contributions.values())
            cumulative += gp_delta
            matrix.append({
                "driver": driver, "game_gp": circuit["official_gp"],
                "feature_events_per_lap": exposures,
                "trait_scores": {trait: scores[trait] for trait in CHRONO_TRAITS},
                "trait_contributions_s": contributions, "gp_cumulative_delta_s": gp_delta,
            })
        cumulative_by_pilot.append({
            "driver": driver, "cumulative_gain_loss_s": cumulative,
            "sign": "net_gain" if cumulative < 0 else "net_loss" if cumulative > 0 else "neutral",
        })
    cumulative_by_pilot.sort(key=lambda row: row["cumulative_gain_loss_s"])
    spread = cumulative_by_pilot[-1]["cumulative_gain_loss_s"] - cumulative_by_pilot[0]["cumulative_gain_loss_s"]
    return {
        "version": VERSION,
        "matrix_kind": "18 game pilots x 18 official GPs; candidate V2 per-lap chronometric delta",
        "source_matrix": "V310/18_circuit_exposure_matrix_v310.json",
        "driver_scores_source": "V304/driver_chronometric_v2_v304.py",
        "official_circuit_count": 18, "game_driver_count": 18,
        "pilot_circuit_row_count": len(matrix),
        "objective": "Minimize the range between the best and worst pilot cumulative natural gain/loss over all 18 GPs.",
        "method": {
            "formula": "sum over GP and feature ((75 - pilot_trait_score) * V2_coefficient * feature_events_per_lap)",
            "neutral_score": NEUTRAL_SCORE, "event_probability": 1.0,
            "driver_affinity_applied": False, "extra_compensation_applied": False,
            "average_or_mean_objective_used": False, "coefficient_sum_constraint_applied": False,
            "sign_convention": "negative = gain; positive = loss",
            "traits": list(CHRONO_TRAITS), "coefficients_v2": dict(COEFFICIENTS_V2),
            "event_exposure_source": "V310 median classified events per lap by circuit; diagnostic exposure only",
        },
        "pilot_circuit_chrono_matrix": matrix, "cumulative_by_pilot": cumulative_by_pilot,
        "cumulative_range_s": spread, "best_pilot": cumulative_by_pilot[0],
        "worst_pilot": cumulative_by_pilot[-1],
        "historical_v2_spread_0_199_reproduced": False,
        "historical_18x18_workbook_recovered": False,
        "coefficients_optimized": False, "production_engine_integrated": False,
    }

def main() -> None:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=str(ROOT / "V311" / "pilot_circuit_chrono_matrix_v311.json"))
    args = parser.parse_args()
    report = build_pilot_circuit_matrix_v311()
    Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"version": VERSION, "rows": report["pilot_circuit_row_count"],
                      "spread_s": report["cumulative_range_s"],
                      "best": report["best_pilot"], "worst": report["worst_pilot"]}, ensure_ascii=False))

if __name__ == "__main__":
    main()

__all__ = ["VERSION", "build_pilot_circuit_matrix_v311"]
