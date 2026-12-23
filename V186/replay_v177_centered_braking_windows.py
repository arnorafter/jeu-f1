#!/usr/bin/env python3
"""Replay the documented V177 centred-window braking calculation.

Input: JSON produced by extract_v177_braking_windows.py.
The calculation deliberately reports speed-integrated distance as a signal
replay candidate; it does not claim GPS-projected physical allocation.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path

import numpy as np

THRESHOLD_MPS2 = 22.222222
REFERENCE = {
    "Bahrain": {"strong": 2131.468, "medium": 2539.441},
    "Silverstone": {"strong": 724.039, "medium": 2380.796},
    "Spa": {"strong": 1508.767, "medium": 3459.883},
}


def replay_lap(samples: list[dict]) -> dict:
    t = np.asarray([
        dt.datetime.fromisoformat(row["date"]).timestamp()
        for row in samples
    ], dtype=float)
    speed = np.asarray([float(row["speed"]) / 3.6 for row in samples])
    brake = np.asarray([float(row["brake"]) for row in samples])

    centers = (t[:-1] + t[1:]) / 2.0
    deceleration = np.full(len(centers), np.nan)
    valid = np.zeros(len(centers), dtype=bool)
    brake_active = np.zeros(len(centers), dtype=bool)

    for i, center in enumerate(centers):
        ids = np.flatnonzero((t >= center - 0.5) & (t <= center + 0.5))
        if len(ids) < 2:
            continue
        gaps = np.diff(t[ids])
        # Include half a local sample period at each edge, as in V186.
        support_span = (
            float(t[ids[-1]] - t[ids[0]])
            + 0.5 * float(gaps[0])
            + 0.5 * float(gaps[-1])
        )
        if not 0.75 <= support_span <= 1.25 or np.any(gaps > 0.75):
            continue
        valid[i] = True
        brake_active[i] = float(np.mean(brake[ids] > 0)) >= 0.5
        deceleration[i] = -float(np.polyfit(t[ids], speed[ids], 1)[0])

    interval_dt = np.diff(t)
    interval_distance = (speed[:-1] + speed[1:]) * 0.5 * interval_dt
    eligible = valid & brake_active & (interval_dt <= 0.75)
    strong = eligible & (deceleration >= THRESHOLD_MPS2)
    medium = eligible & (deceleration > 0) & (deceleration < THRESHOLD_MPS2)

    return {
        "sample_count": len(samples),
        "valid_windows": int(valid.sum()),
        "brake_active_positive_deceleration_windows": int(
            (eligible & (deceleration > 0)).sum()
        ),
        "strong_distance_m": float(interval_distance[strong].sum()),
        "medium_distance_m": float(interval_distance[medium].sum()),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input_json", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    source = json.loads(args.input_json.read_text(encoding="utf-8"))

    results = {"threshold_mps2": THRESHOLD_MPS2, "circuits": {}, "totals": {}}
    totals = {"strong": 0.0, "medium": 0.0}
    for circuit in ("Bahrain", "Silverstone", "Spa"):
        laps = source["circuits"][circuit]["laps"]
        circuit_total = {"strong": 0.0, "medium": 0.0}
        lap_results = []
        for lap in laps:
            result = replay_lap(lap["samples"])
            circuit_total["strong"] += result["strong_distance_m"]
            circuit_total["medium"] += result["medium_distance_m"]
            lap_results.append({
                "driver_number": lap["driver_number"],
                "date_start": lap["date_start"],
                **result,
            })
        reference = REFERENCE[circuit]
        results["circuits"][circuit] = {
            "laps": lap_results,
            "calculated_m": circuit_total,
            "reference_m": reference,
            "absolute_error_pct": {
                key: abs(circuit_total[key] - reference[key]) / reference[key] * 100
                for key in ("strong", "medium")
            },
        }
        for key in totals:
            totals[key] += circuit_total[key]

    reference_global = {
        "strong": sum(x["strong"] for x in REFERENCE.values()),
        "medium": sum(x["medium"] for x in REFERENCE.values()),
    }
    results["totals"] = {
        "calculated_m": totals,
        "reference_m": reference_global,
        "signed_error_pct": {
            key: (totals[key] - reference_global[key]) / reference_global[key] * 100
            for key in totals
        },
        "distance_basis": "mean car_data speed multiplied by elapsed interval",
        "status": "EXPLORATORY_NOT_GPS_ALLOCATED",
    }
    rendered = json.dumps(results, indent=2)
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
