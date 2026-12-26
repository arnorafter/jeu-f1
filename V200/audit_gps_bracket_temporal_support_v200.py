from __future__ import annotations

"""V200: quantify temporal support around the V199 common-GPS brackets.

This is a diagnostic-only post-processing step. It adds no time threshold,
does not interpolate telemetry, and never confirms an overtaking event.
"""

import argparse
import json
from datetime import datetime
from pathlib import Path
from statistics import median
from typing import Any


def parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError(f"Timestamp must include a timezone: {value}")
    return parsed


def nearest_rank_percentile(values: list[float], percentile: float) -> float | None:
    if not values:
        return None
    if not 0 < percentile <= 100:
        raise ValueError("percentile must be in (0, 100]")
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, int((percentile / 100) * len(ordered) + 0.999999) - 1))
    return round(ordered[index], 6)


def distribution(values: list[float]) -> dict[str, Any]:
    if not values:
        return {"count": 0, "min_s": None, "median_s": None, "p95_s": None, "max_s": None}
    return {
        "count": len(values),
        "min_s": round(min(values), 6),
        "median_s": round(median(values), 6),
        "p95_s": nearest_rank_percentile(values, 95),
        "max_s": round(max(values), 6),
    }


def analyze_brackets(v199: dict[str, Any]) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    widths_by_status: dict[str, list[float]] = {}
    widths_by_circuit: dict[str, list[float]] = {}
    status_counts: dict[str, int] = {}
    incomplete_count = 0

    for event in v199.get("events", []):
        circuit = str(event.get("circuit", "UNKNOWN"))
        for snapshot in event.get("snapshots", []):
            before = snapshot.get("gps_sample_before_or_at")
            after = snapshot.get("gps_sample_after_or_at")
            width_s: float | None = None
            left_s: float | None = None
            right_s: float | None = None
            bracket_valid = False

            if before is not None and after is not None:
                before_time = parse_time(str(before["timestamp"]))
                after_time = parse_time(str(after["timestamp"]))
                position_time = parse_time(str(snapshot["position_timestamp"]))
                if before_time > position_time or after_time < position_time:
                    raise ValueError(
                        f"GPS bracket does not enclose position timestamp: {circuit} "
                        f"{snapshot['position_timestamp']}"
                    )
                if before_time > after_time:
                    raise ValueError(f"GPS bracket is reversed: {circuit}")
                left_s = round((position_time - before_time).total_seconds(), 6)
                right_s = round((after_time - position_time).total_seconds(), 6)
                width_s = round((after_time - before_time).total_seconds(), 6)
                if width_s < 0:
                    raise ValueError(f"Negative bracket width: {circuit}")
                bracket_valid = True
                widths_by_status.setdefault(str(snapshot.get("bracket_status")), []).append(width_s)
                widths_by_circuit.setdefault(circuit, []).append(width_s)
            else:
                incomplete_count += 1

            status = str(snapshot.get("bracket_status", "UNKNOWN"))
            status_counts[status] = status_counts.get(status, 0) + 1
            rows.append({
                "circuit": circuit,
                "session_key": event.get("session_key"),
                "event_date": event.get("event_date"),
                "attacker_driver_number": event.get("attacker_driver_number"),
                "defender_driver_number": event.get("defender_driver_number"),
                "position_timestamp": snapshot.get("position_timestamp"),
                "seconds_from_candidate_event": snapshot.get("seconds_from_candidate_event"),
                "position_order": snapshot.get("position_order"),
                "bracket_status": status,
                "before_timestamp": before.get("timestamp") if before else None,
                "after_timestamp": after.get("timestamp") if after else None,
                "before_offset_s": left_s,
                "after_offset_s": right_s,
                "bracket_width_s": width_s,
                "same_gps_timestamp": bool(snapshot.get("same_gps_timestamp_bracket", False)),
                "gps_order_before": before.get("gps_order") if before else None,
                "gps_order_after": after.get("gps_order") if after else None,
                "bracket_valid": bracket_valid,
                "pass_confirmed": False,
            })

    widths = [row["bracket_width_s"] for row in rows if row["bracket_width_s"] is not None]
    by_status = {key: distribution(value) for key, value in sorted(widths_by_status.items())}
    by_circuit = {key: distribution(value) for key, value in sorted(widths_by_circuit.items())}

    return {
        "schema": "V200_GPS_BRACKET_TEMPORAL_SUPPORT_V1",
        "source_schema": v199.get("schema"),
        "method": {
            "input": "V199 recorded common-GPS bracket audit",
            "bracket_width": "after GPS timestamp minus before GPS timestamp",
            "offsets": "position timestamp minus before; after minus position timestamp",
            "percentile": "nearest-rank percentile",
            "thresholds": None,
            "gps_interpolation": False,
            "promotion_policy": "DIAGNOSTIC_ONLY; pass_confirmed is always false",
        },
        "summary": {
            "candidate_events": len(v199.get("events", [])),
            "position_snapshots_analyzed": len(rows),
            "complete_brackets": len(widths),
            "incomplete_brackets": incomplete_count,
            "bracket_status_counts": status_counts,
            "bracket_width_s": distribution(widths),
            "bracket_width_by_status_s": by_status,
            "bracket_width_by_circuit_s": by_circuit,
            "confirmed_passes": 0,
        },
        "snapshots": rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--v199", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("V200/gps_bracket_temporal_support_v200.json"))
    args = parser.parse_args()
    source = json.loads(args.v199.read_text(encoding="utf-8"))
    result = analyze_brackets(source)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
