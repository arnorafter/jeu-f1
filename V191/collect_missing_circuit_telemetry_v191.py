from __future__ import annotations

"""V191: historical telemetry supplement for the two circuits absent from OpenF1 2024.

FastF1 timing-position changes are candidate events only. Pit cycles, lap timing
semantics and missing samples can explain changes; no pass is auto-confirmed.
Raw car and position channels are kept separate to avoid merged/interpolated traces.
"""
import argparse
import json
from pathlib import Path
from typing import Any

TARGETS = {
    "Germany Hockenheim": {"year": 2019, "event": "German Grand Prix"},
    "Germany Nürburgring": {"year": 2020, "event": "Eifel Grand Prix"},
}
SAMPLE_LIMIT = 3


def _clean(value: Any) -> Any:
    if value is None:
        return None
    if hasattr(value, "isoformat"):
        try:
            return value.isoformat()
        except (TypeError, ValueError):
            pass
    try:
        # pandas/numpy scalar support without importing pandas in pure helpers
        if value != value:
            return None
    except (TypeError, ValueError):
        pass
    if hasattr(value, "item"):
        try:
            return value.item()
        except (ValueError, TypeError):
            pass
    return value


def find_order_changes(rows: list[dict[str, Any]], limit: int = SAMPLE_LIMIT) -> list[dict[str, Any]]:
    """Find pairwise race-position inversions between adjacent completed lap snapshots."""
    if limit < 1:
        raise ValueError("limit must be >= 1")
    by_lap: dict[int, dict[str, int]] = {}
    for row in rows:
        try:
            lap_no, driver, position = int(row["LapNumber"]), str(row["Driver"]), int(row["Position"])
        except (KeyError, TypeError, ValueError):
            continue
        by_lap.setdefault(lap_no, {})[driver] = position

    candidates = []
    for lap_no in sorted(by_lap):
        previous = by_lap.get(lap_no - 1, {})
        current = by_lap[lap_no]
        common = sorted(set(previous) & set(current))
        for i, first in enumerate(common):
            for second in common[i + 1:]:
                before = previous[first] - previous[second]
                after = current[first] - current[second]
                if before * after < 0:
                    candidates.append({
                        "lap_number": lap_no,
                        "driver_a": first,
                        "driver_b": second,
                        "positions_previous_lap": {first: previous[first], second: previous[second]},
                        "positions_current_lap": {first: current[first], second: current[second]},
                        "status": "UNCLASSIFIED_POSITION_ORDER_CHANGE_REQUIRES_PIT_AND_GEOMETRIC_REVIEW",
                    })
                    if len(candidates) >= limit:
                        return candidates
    return candidates


def _records(frame: Any, columns: tuple[str, ...]) -> list[dict[str, Any]]:
    if frame is None or getattr(frame, "empty", False):
        return []
    available = [column for column in columns if column in frame.columns]
    return [{key: _clean(value) for key, value in row.items()}
            for row in frame[available].to_dict("records")]


def collect_target(target: str, config: dict[str, Any], cache_dir: Path,
                  sample_limit: int = SAMPLE_LIMIT) -> dict[str, Any]:
    import fastf1

    cache_dir.mkdir(parents=True, exist_ok=True)
    fastf1.Cache.enable_cache(str(cache_dir))
    session = fastf1.get_session(config["year"], config["event"], "R")
    session.load(laps=True, telemetry=True, weather=False, messages=False)
    laps = session.laps
    rows = laps[["Driver", "LapNumber", "Position"]].to_dict("records")
    candidates = find_order_changes(rows, sample_limit)

    lap_lookup = {}
    for _, lap in laps.iterlaps():
        try:
            key = (str(lap["Driver"]), int(lap["LapNumber"]))
            lap_lookup[key] = lap
        except (KeyError, TypeError, ValueError):
            continue

    for candidate in candidates:
        telemetry = {}
        for driver in (candidate["driver_a"], candidate["driver_b"]):
            lap = lap_lookup.get((driver, candidate["lap_number"]))
            if lap is None:
                telemetry[driver] = {"car_data": [], "position_data": [], "status": "LAP_NOT_AVAILABLE"}
                continue
            car = lap.get_car_data()
            pos = lap.get_pos_data()
            telemetry[driver] = {
                "car_data": _records(car, ("Date", "Time", "SessionTime", "Speed", "RPM", "nGear", "Throttle", "Brake", "DRS")),
                "position_data": _records(pos, ("Date", "Time", "SessionTime", "X", "Y", "Z", "Status")),
                "pit_in_time": _clean(lap.get("PitInTime")),
                "pit_out_time": _clean(lap.get("PitOutTime")),
                "status": "RAW_CHANNELS_CAPTURED_SEPARATELY",
            }
        candidate["telemetry_by_driver"] = telemetry

    return {
        "target": target,
        "status": "COLLECTED" if candidates else "SESSION_LOADED_NO_POSITION_ORDER_CANDIDATE",
        "source": "FastF1 historical timing and telemetry",
        "session": {"year": config["year"], "event": config["event"], "session": "Race"},
        "race_lap_rows": len(rows),
        "candidate_count": len(candidates),
        "candidates": candidates,
        "limitations": [
            "A lap-boundary position-order change is not proof of an on-track pass.",
            "Pit-in and pit-out timing is retained as alternative-cause context.",
            "Car and position channels are exported separately; no synthetic interpolation is added by this collector.",
            "Coordinates require track-specific geometric review and do not alone establish lateral overlap.",
        ],
    }


def collect_all(cache_dir: Path, sample_limit: int = SAMPLE_LIMIT,
                collector=collect_target) -> dict[str, Any]:
    circuits = [collector(target, config, cache_dir, sample_limit) for target, config in TARGETS.items()]
    return {
        "schema": "V191_MISSING_CIRCUIT_HISTORICAL_TELEMETRY_V1",
        "target_count": len(TARGETS),
        "circuits": circuits,
        "promotion_policy": "NO_CANDIDATE_IS_CONFIRMED_AS_ON_TRACK_BY_THIS_SUPPLEMENT",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("V191/missing_circuit_telemetry_v191.json"))
    parser.add_argument("--cache-dir", type=Path, default=Path(".fastf1-cache"))
    parser.add_argument("--sample-limit", type=int, default=SAMPLE_LIMIT)
    args = parser.parse_args()
    result = collect_all(args.cache_dir, args.sample_limit)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "target_count": result["target_count"],
        "circuits": [{"target": c["target"], "status": c["status"], "candidate_count": c["candidate_count"]}
                     for c in result["circuits"]],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
