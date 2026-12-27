"""Compare numerical acceleration smoothing candidates on raw OpenF1 car_data.

This is a diagnostic only: it does not assign circuit geometry masks or produce
V178 feature volumes. All derivatives use actual UTC timestamps.
"""
from __future__ import annotations
import argparse, csv, gzip, json
from pathlib import Path
import numpy as np

METHODS = ("raw_gradient", "smooth_speed_then_gradient",
           "gradient_then_smooth", "local_ols", "backward_then_smooth")


def _rolling_mean(values: np.ndarray, times: np.ndarray, half_window: float = 0.5) -> np.ndarray:
    return np.asarray([
        values[(times >= t-half_window) & (times <= t+half_window)].mean()
        for t in times
    ])


def acceleration_candidates(times: np.ndarray, speed_kmh: np.ndarray) -> dict[str, np.ndarray]:
    """Return m/s² candidates at samples, using a centered ~1s window."""
    t = np.asarray(times, dtype=float)
    v = np.asarray(speed_kmh, dtype=float) / 3.6
    if len(t) < 3 or len(t) != len(v) or np.any(np.diff(t) <= 0):
        raise ValueError("need >=3 aligned samples and strictly increasing times")
    raw = np.gradient(v, t)
    smoothed_speed = _rolling_mean(v, t)
    gradient_then_smooth = _rolling_mean(raw, t)
    local_ols = []
    for center in t:
        mask = (t >= center-0.5) & (t <= center+0.5)
        local_ols.append(np.polyfit(t[mask], v[mask], 1)[0] if mask.sum() >= 2 else 0.0)
    backward = np.r_[0.0, np.diff(v) / np.diff(t)]
    return {
        "raw_gradient": raw,
        "smooth_speed_then_gradient": np.gradient(smoothed_speed, t),
        "gradient_then_smooth": gradient_then_smooth,
        "local_ols": np.asarray(local_ols),
        "backward_then_smooth": _rolling_mean(backward, t),
    }


def audit_lap(path: Path) -> dict:
    with gzip.open(path, "rt", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    times = np.asarray([
        __import__("datetime").datetime.fromisoformat(r["date"].replace("Z", "+00:00")).timestamp()
        for r in rows
    ])
    speed = np.asarray([float(r["speed"]) for r in rows])
    throttle = np.asarray([float(r["throttle"]) for r in rows])
    acc = acceleration_candidates(times, speed)
    dt = np.diff(times)
    distance = (speed[:-1] + speed[1:]) / 7.2 * dt
    valid = (dt > 0) & (dt <= 0.75)
    mean_throttle = (throttle[:-1] + throttle[1:]) / 2
    result = {"lap": path.parent.name, "samples": len(rows),
              "valid_interval_distance_m": round(float(distance[valid].sum()), 1),
              "methods": {}}
    for name, values in acc.items():
        interval_acc = (values[:-1] + values[1:]) / 2
        eligible = valid & (interval_acc > 0) & (mean_throttle >= 60)
        eligible95 = valid & (interval_acc > 0) & (mean_throttle >= 95)
        result["methods"][name] = {
            "positive_accel_throttle60_distance_m": round(float(distance[eligible].sum()), 1),
            "positive_accel_throttle95_distance_m": round(float(distance[eligible95].sum()), 1),
            "intervals60": int(eligible.sum()), "intervals95": int(eligible95.sum())
        }
    return result


def audit(raw_root: Path) -> dict:
    circuits = {}
    for circuit in ("canada", "japan", "austria"):
        paths = sorted((raw_root / circuit).glob("driver_*_lap_*/car_data.csv.gz"))
        if len(paths) != 6:
            raise ValueError(f"{circuit}: expected 6 laps, found {len(paths)}")
        laps = [audit_lap(p) for p in paths]
        summary = {}
        for method in METHODS:
            summary[method] = {}
            for metric in ("positive_accel_throttle60_distance_m",
                           "positive_accel_throttle95_distance_m", "intervals60", "intervals95"):
                summary[method][metric] = round(sum(x["methods"][method][metric] for x in laps), 1)
        circuits[circuit] = {"lap_count": len(laps), "summary": summary, "laps": laps}
    return {
        "version": "V186 diagnostic 12",
        "scope": "raw speed/throttle only; six V178 witness laps per circuit",
        "not_a_v178_reproduction": True,
        "limitations": [
            "No GPS projection or 250m/120m masks are applied in this comparison.",
            "No event volumes are promoted; this isolates numerical acceleration only.",
            "Positive-acceleration distance is a diagnostic upper-bound indicator, not a feature distance."
        ],
        "circuits": circuits
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.raw_root)
    args.output.write_text(json.dumps(result, indent=2) + "\\n", encoding="utf-8")
    print(json.dumps({c: v["summary"] for c, v in result["circuits"].items()}, indent=2))


if __name__ == "__main__":
    main()
