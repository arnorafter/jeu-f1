"""Exploratory 18-lap replay of V177 braking volumes using synchronized GPS distance.

Inputs are JSON exports:
- car_data: selected_extra.json (circuit sheet -> six laps -> telemetry rows)
- gps_projection: projection JSON (circuit -> six laps -> timestamps + wrapped_s)

This script is deliberately diagnostic: it rejects a lap with a non-positive
projected GPS step and does not claim historical reproduction.
"""
from __future__ import annotations
import argparse
import datetime as dt
import json
import numpy as np

SHEETS = {"3": "Bahreïn", "17": "Silverstone", "24": "Belgique"}
BRAKING_SPLIT_MPS2 = 22.222222
MAX_GPS_GAP_S = 0.75
REFERENCES = {
    "3": {"strong": 2131.468, "medium": 2539.441},
    "17": {"strong": 724.039, "medium": 2380.796},
    "24": {"strong": 1508.767, "medium": 3459.883},
}


def replay_lap(rows, gps):
    t = np.array([dt.datetime.fromisoformat(x["date"]).timestamp() for x in rows])
    speed = np.array([float(x["speed"]) / 3.6 for x in rows])
    brake = np.array([float(x["brake"]) for x in rows])
    gt = np.asarray(gps["timestamps"], float)
    wrapped = np.asarray(gps["wrapped_s"], float)
    length = float(gps["centerline_length_m"])
    if len(gt) < 3 or len(gt) != len(wrapped) or np.any(np.diff(gt) <= 0):
        return {"status": "REJECT_GPS_TIMESTAMPS"}
    delta = (np.diff(wrapped) + length / 2) % length - length / 2
    if np.median(delta) < 0:
        delta = -delta
    if np.any(delta <= 0):
        return {"status": "REJECT_NONPOSITIVE_GPS_STEP",
                "nonpositive_steps": int(np.sum(delta <= 0)),
                "minimum_step_m": float(delta.min())}
    gps_s = np.r_[0.0, np.cumsum(delta)]

    right = np.searchsorted(gt, t, side="left")
    exact = np.zeros(len(t), dtype=bool)
    inside = right < len(gt)
    exact[inside] = gt[right[inside]] == t[inside]
    inrange = (t >= gt[0]) & (t <= gt[-1])
    left = np.clip(right - 1, 0, len(gt) - 2)
    gap = gt[left + 1] - gt[left]
    gps_ok = inrange & (exact | ((~exact) & (gap <= MAX_GPS_GAP_S)))
    s = np.full(len(t), np.nan)
    s[gps_ok] = np.interp(t[gps_ok], gt, gps_s)

    centers = (t[:-1] + t[1:]) / 2
    decel = np.full(len(centers), np.nan)
    active = np.zeros(len(centers), bool)
    window_ok = np.zeros(len(centers), bool)
    for i, center in enumerate(centers):
        ids = np.flatnonzero((t >= center - 0.5) & (t <= center + 0.5))
        if len(ids) < 2:
            continue
        gaps = np.diff(t[ids])
        span = t[ids[-1]] - t[ids[0]] + 0.5 * (gaps[0] + gaps[-1])
        if not (0.75 <= span <= 1.25) or np.any(gaps > 0.75) or not gps_ok[ids].all():
            continue
        window_ok[i] = True
        active[i] = np.mean(brake[ids] > 0) >= 0.5
        decel[i] = -np.polyfit(t[ids], speed[ids], 1)[0]

    dt_s = np.diff(t)
    gps_intervals = gps_ok[:-1] & gps_ok[1:] & np.isfinite(s[:-1]) & np.isfinite(s[1:])
    valid = gps_intervals & (dt_s <= 0.75) & window_ok & active & (decel > 0)
    distance = np.diff(s)
    strong = valid & (decel >= BRAKING_SPLIT_MPS2)
    medium = valid & (decel < BRAKING_SPLIT_MPS2)
    return {
        "status": "OK",
        "gps_valid_car_samples": int(gps_ok.sum()),
        "valid_windows": int(window_ok.sum()),
        "brake_active_windows": int((window_ok & active).sum()),
        "strong_braking_m": float(distance[strong].sum()),
        "medium_braking_m": float(distance[medium].sum()),
        "excluded_gps_car_samples": int((~gps_ok).sum()),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--car-data", required=True)
    parser.add_argument("--gps-projection", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    car = json.load(open(args.car_data, encoding="utf-8"))
    gps = json.load(open(args.gps_projection, encoding="utf-8"))
    result = {}
    totals = {"strong": 0.0, "medium": 0.0}
    for sheet, circuit in SHEETS.items():
        result[circuit] = []
        for i, rows in enumerate(car[sheet]):
            item = replay_lap(rows, gps[circuit][i])
            item["lap_index"] = i + 1
            result[circuit].append(item)
            if item["status"] == "OK":
                totals["strong"] += item["strong_braking_m"]
                totals["medium"] += item["medium_braking_m"]
        for feature in ("strong", "medium"):
            result[circuit + "_summary_" + feature] = {
                "measured_m": round(sum(x.get(feature + "_braking_m", 0.0)
                                        for x in result[circuit]), 3),
                "reference_m": REFERENCES[sheet][feature],
            }
    result["overall"] = {
        "measured_m": {k: round(v, 3) for k, v in totals.items()},
        "reference_m": {"strong": 4364.274, "medium": 8380.120},
        "valid_laps": sum(x["status"] == "OK" for c in SHEETS.values()
                          for x in result[c]),
        "total_laps": 18,
        "status": "EXPLORATORY_NOT_HISTORICALLY_REPRODUCED",
    }
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(json.dumps(result["overall"], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
