from __future__ import annotations

import argparse
import csv
import gzip
import json
from datetime import datetime
from pathlib import Path
from statistics import median
from typing import Any

MAX_GAP_S = 0.75
MIN_COVERAGE_PCT = 94.0
MIN_SAMPLES = 200


def parse_timestamp(value: str) -> float:
    text = value.strip().replace("Z", "+00:00")
    return datetime.fromisoformat(text).timestamp()


def stream_quality(path: Path, max_gap_s: float = MAX_GAP_S) -> dict[str, Any]:
    with gzip.open(path, "rt", newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    timestamps = [parse_timestamp(row["date"]) for row in rows]
    if len(timestamps) < 2:
        return {
            "samples": len(timestamps), "span_s": 0.0, "median_gap_s": None,
            "max_gap_s": None, "coverage_pct": 0.0, "gaps_over_limit": 0,
            "valid": False,
        }
    source_monotonic = all(b >= a for a, b in zip(timestamps, timestamps[1:]))
    ordered = sorted(timestamps)
    gaps = [b - a for a, b in zip(ordered, ordered[1:])]
    span = sum(gaps)
    covered = sum(gap for gap in gaps if gap <= max_gap_s)
    coverage_pct = (100.0 * covered / span) if span else 0.0
    return {
        "samples": len(timestamps),
        "span_s": round(span, 3),
        "median_gap_s": round(median(gaps), 3),
        "max_gap_s": round(max(gaps), 3),
        "coverage_pct": round(coverage_pct, 3),
        "gaps_over_limit": sum(gap > max_gap_s for gap in gaps),
        "source_monotonic": source_monotonic,
        "valid": len(timestamps) >= MIN_SAMPLES and coverage_pct >= MIN_COVERAGE_PCT,
    }


def audit(root: Path) -> dict[str, Any]:
    laps: list[dict[str, Any]] = []
    for car_path in sorted(root.glob("*/driver_*_lap_*/car_data.csv.gz")):
        lap_dir = car_path.parent
        gps_path = lap_dir / "location.csv.gz"
        car = stream_quality(car_path)
        gps = stream_quality(gps_path) if gps_path.exists() else {
            "samples": 0, "span_s": 0.0, "median_gap_s": None,
            "max_gap_s": None, "coverage_pct": 0.0, "gaps_over_limit": 0,
            "valid": False,
        }
        relative = lap_dir.relative_to(root).as_posix()
        laps.append({
            "circuit": lap_dir.parent.name,
            "lap_ref": relative,
            "car_data": car,
            "location": gps,
            "valid": bool(car["valid"] and gps["valid"]),
        })

    circuits: list[dict[str, Any]] = []
    for circuit in sorted({lap["circuit"] for lap in laps}):
        group = [lap for lap in laps if lap["circuit"] == circuit]
        circuits.append({
            "circuit": circuit,
            "laps": len(group),
            "valid_laps": sum(lap["valid"] for lap in group),
            "car_data_samples": sum(lap["car_data"]["samples"] for lap in group),
            "location_samples": sum(lap["location"]["samples"] for lap in group),
            "mean_car_coverage_pct": round(sum(lap["car_data"]["coverage_pct"] for lap in group) / len(group), 3),
            "mean_location_coverage_pct": round(sum(lap["location"]["coverage_pct"] for lap in group) / len(group), 3),
            "max_car_gap_s": max(lap["car_data"]["max_gap_s"] or 0 for lap in group),
            "max_location_gap_s": max(lap["location"]["max_gap_s"] or 0 for lap in group),
            "laps_with_any_gap_over_limit": sum(
                lap["car_data"]["gaps_over_limit"] > 0 or lap["location"]["gaps_over_limit"] > 0
                for lap in group
            ),
        })
    return {
        "version": "V181",
        "method": {
            "max_gap_s": MAX_GAP_S,
            "min_coverage_pct": MIN_COVERAGE_PCT,
            "min_samples_per_stream": MIN_SAMPLES,
            "gap_handling": "exclude only intervals wider than max_gap_s; do not interpolate or discard an otherwise valid lap",
        },
        "summary": {
            "circuits": len(circuits),
            "laps": len(laps),
            "valid_laps": sum(lap["valid"] for lap in laps),
            "car_data_samples": sum(lap["car_data"]["samples"] for lap in laps),
            "location_samples": sum(lap["location"]["samples"] for lap in laps),
            "min_car_coverage_pct": min((lap["car_data"]["coverage_pct"] for lap in laps), default=0),
            "min_location_coverage_pct": min((lap["location"]["coverage_pct"] for lap in laps), default=0),
        },
        "circuits_detail": circuits,
        "laps_detail": laps,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.root)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False))
    for circuit in result["circuits_detail"]:
        print(json.dumps(circuit, ensure_ascii=False))


if __name__ == "__main__":
    main()
