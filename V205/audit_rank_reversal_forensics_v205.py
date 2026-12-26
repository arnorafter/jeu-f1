from __future__ import annotations

"""V205: focused chronology and GPS-support audit of V204 rank reversals.

This is evidence triage only. It never infers a pass, vehicle overlap, or
sporting event from a rank transition or point-to-point GPS distance.
"""

import argparse
import json
from datetime import datetime
from pathlib import Path
from statistics import median
from typing import Any


def _parse_stamp(value: str) -> datetime:
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        raise ValueError("Timestamps must include a timezone")
    return stamp


def _bracket_support(bracket: dict[str, Any] | None) -> dict[str, Any] | None:
    if bracket is None:
        return None
    samples = [bracket.get("before_or_at"), bracket.get("after_or_at")]
    samples = [sample for sample in samples if sample is not None]
    if not samples:
        return {"sample_count": 0, "offsets_s": [], "bracket_span_s": None, "distances_m": []}
    offsets = [round(float(sample["seconds_from_target_snapshot"]), 6) for sample in samples]
    return {
        "sample_count": len(samples),
        "offsets_s": offsets,
        "bracket_span_s": round(max(offsets) - min(offsets), 6) if len(offsets) == 2 else None,
        "distances_m": [float(sample["pairwise_distance_m"]) for sample in samples],
    }


def audit_rank_reversal_cases(source: dict[str, Any]) -> dict[str, Any]:
    cases = []
    for row in source.get("events", []):
        if row.get("position_order_changed_at_next_snapshot") is not True:
            continue
        event_snapshot = row.get("event_position_snapshot")
        next_snapshot = row.get("first_following_position_snapshot")
        if not event_snapshot or not next_snapshot:
            raise ValueError("A rank reversal must include both event and following snapshots")
        event_time = _parse_stamp(str(event_snapshot["timestamp"]))
        next_time = _parse_stamp(str(next_snapshot["timestamp"]))
        elapsed = (next_time - event_time).total_seconds()
        if elapsed <= 0:
            raise ValueError("Following rank snapshot must be strictly later than event")
        if next_snapshot.get("position_order") != "DEFENDER_AHEAD":
            raise ValueError("V205 scope expects rank reversals placing the defender ahead")

        event_gps = _bracket_support(row.get("event_gps_bracket"))
        next_gps = _bracket_support(row.get("next_position_gps_bracket"))
        if event_gps and next_gps:
            evidence_status = "RANK_REVERSAL_WITH_TWO_GPS_BRACKETS"
        elif event_gps:
            evidence_status = "RANK_REVERSAL_EVENT_GPS_ONLY"
        elif next_gps:
            evidence_status = "RANK_REVERSAL_NEXT_GPS_ONLY"
        else:
            evidence_status = "RANK_REVERSAL_WITHOUT_GPS_BRACKETS"

        cases.append({
            "circuit": row.get("circuit"),
            "session_key": row.get("session_key"),
            "event_date": row.get("event_date"),
            "attacker_driver_number": row.get("attacker_driver_number"),
            "defender_driver_number": row.get("defender_driver_number"),
            "event_order": event_snapshot.get("position_order"),
            "next_order": next_snapshot.get("position_order"),
            "seconds_to_next_rank_snapshot": round(elapsed, 6),
            "event_gps_support": event_gps,
            "next_gps_support": next_gps,
            "evidence_status": evidence_status,
            "pass_confirmed": False,
        })

    cases.sort(key=lambda case: (case["circuit"] or "", case["session_key"] or -1, case["event_date"] or ""))
    elapsed_values = [case["seconds_to_next_rank_snapshot"] for case in cases]
    status_counts: dict[str, int] = {}
    for case in cases:
        status = case["evidence_status"]
        status_counts[status] = status_counts.get(status, 0) + 1
    return {
        "schema": "V205_FIVE_RANK_REVERSAL_FORENSICS_V1",
        "source_schema": source.get("schema"),
        "method": {
            "scope": "only V204 events whose next common position snapshot changes order to DEFENDER_AHEAD",
            "gps": "reuse exact V204 before/after samples; no interpolation or new distance calculation",
            "interpretation": "rank and GPS support are descriptive and remain separate",
            "thresholds": None,
            "promotion_policy": "DIAGNOSTIC_ONLY; pass_confirmed is always false",
        },
        "summary": {
            "rank_reversal_cases": len(cases),
            "evidence_status_counts": status_counts,
            "seconds_to_next_snapshot": {
                "count": len(elapsed_values),
                "median": round(float(median(elapsed_values)), 6) if elapsed_values else None,
                "min": round(min(elapsed_values), 6) if elapsed_values else None,
                "max": round(max(elapsed_values), 6) if elapsed_values else None,
            },
            "confirmed_passes": 0,
        },
        "cases": cases,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--v204", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("V205/rank_reversal_forensics_v205.json"))
    args = parser.parse_args()
    source = json.loads(args.v204.read_text(encoding="utf-8"))
    result = audit_rank_reversal_cases(source)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
