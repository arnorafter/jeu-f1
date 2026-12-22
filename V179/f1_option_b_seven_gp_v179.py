"""V179 Option B pilot-score and seven-GP partial calculation."""
from __future__ import annotations
from typing import Any

FEATURES = ("FP", "FM", "VR", "VL", "AP", "AM")
CIRCUITS = ("Bahrain", "Silverstone", "Spa", "Canada", "Japan", "Monza", "Austria")
WEIGHTS = {"FP": 4, "FM": 2, "VR": 2, "VL": 1, "AP": 1, "AM": 4}


def compute_option_b_seven_gp_v179(data: dict[str, Any]) -> dict[str, Any]:
    pilots = data["pilot_scores"]
    volumes = data["volume_matrix_m"]
    if len(pilots) != 18 or len({p["pilot"] for p in pilots}) != 18:
        raise ValueError("Expected 18 unique game pilots")
    if tuple(volumes) != CIRCUITS:
        raise ValueError("Expected the seven quality-gated circuits")
    for p in pilots:
        if set(FEATURES) - set(p):
            raise ValueError(f"Missing six-feature score for {p['pilot']}")

    means = {k: sum(p[k] for p in pilots) / 18 for k in FEATURES}
    totals = {k: sum(volumes[c][k] for c in CIRCUITS) for k in FEATURES}
    raw = {p["pilot"]: {} for p in pilots}
    for p in pilots:
        for c in CIRCUITS:
            raw[p["pilot"]][c] = sum(
                (p[k] - means[k]) * WEIGHTS[k] * (volumes[c][k] / totals[k])
                for k in FEATURES
            )
    centered = {}
    for c in CIRCUITS:
        gp_mean = sum(raw[p["pilot"]][c] for p in pilots) / 18
        for p in pilots:
            centered.setdefault(p["pilot"], {})[c] = raw[p["pilot"]][c] - gp_mean

    spreads = {
        c: max(centered[p["pilot"]][c] for p in pilots) - min(centered[p["pilot"]][c] for p in pilots)
        for c in CIRCUITS
    }
    target = float(data["formula"]["target_mean_gp_amplitude_s"])
    scale = target / (sum(spreads.values()) / len(CIRCUITS))
    deltas = {}
    for p in pilots:
        vals = {c: -centered[p["pilot"]][c] * scale for c in CIRCUITS}
        vals["cumul_7gp_s"] = sum(vals.values())
        deltas[p["pilot"]] = vals

    amplitudes = {
        c: max(deltas[p["pilot"]][c] for p in pilots) - min(deltas[p["pilot"]][c] for p in pilots)
        for c in CIRCUITS
    }
    return {
        "pilot_count": len(pilots),
        "circuits": len(CIRCUITS),
        "means": means,
        "volume_totals_m": totals,
        "scale_factor_K": scale,
        "amplitude_by_gp_s": amplitudes,
        "mean_gp_amplitude_s": sum(amplitudes.values()) / len(CIRCUITS),
        "season_7gp_extreme_gap_s": max(v["cumul_7gp_s"] for v in deltas.values()) - min(v["cumul_7gp_s"] for v in deltas.values()),
        "deltas": deltas,
        "full_18gp_result": False,
    }


__all__ = ["FEATURES", "WEIGHTS", "compute_option_b_seven_gp_v179"]
