"""V466 — guarded handoff of explicit lateral telemetry to the existing V464 resolver.

No lateral position is inferred from longitudinal progress. A frame is forwarded
only when it contains all 18 known cars and a finite signed lateral offset for
each car. V464/V155 remain the sole geometric outcome path.
"""
from __future__ import annotations

from math import isfinite
from typing import Any, Mapping, Sequence

from V158.f1_runtime_progress_recorder_v158 import RuntimeCarStateV158, RuntimeSnapshotV158


def forward_explicit_lateral_snapshot_v466(
    ingress: Any,
    timestamp_s: float,
    car_rows: Sequence[Mapping[str, Any]],
    *,
    race_laps: int,
) -> dict[str, Any]:
    """Forward a complete measured lateral frame; fail closed if any offset is absent."""
    if ingress is None:
        return {"version": "V466", "forwarded": False, "reason": "NO_GEOMETRIC_INGRESS"}
    if not isinstance(timestamp_s, (int, float)) or isinstance(timestamp_s, bool) or not isfinite(timestamp_s):
        raise ValueError("V466 timestamp must be finite")
    if type(race_laps) is not int or race_laps < 1:
        raise ValueError("V466 race_laps must be a positive integer")
    rows = tuple(car_rows)
    expected = tuple(ingress.car_ids)
    if len(rows) != 18:
        return {"version": "V466", "forwarded": False, "reason": "INCOMPLETE_18_CAR_FRAME",
                "received_cars": len(rows), "required_cars": 18}
    by_id = {}
    for row in rows:
        if not isinstance(row, Mapping) or not row.get("car_id"):
            raise ValueError("V466 rows require a car_id")
        car_id = str(row["car_id"])
        if car_id in by_id:
            raise ValueError("V466 frame contains duplicate car IDs")
        by_id[car_id] = row
    if set(by_id) != set(expected):
        return {"version": "V466", "forwarded": False, "reason": "CAR_GRID_MISMATCH"}
    if any(row.get("lateral_offset_m") is None for row in by_id.values()):
        return {"version": "V466", "forwarded": False, "reason": "LATERAL_OFFSETS_UNAVAILABLE",
                "lateral_position_available": False}
    runtime_rows = []
    for car_id in expected:
        row = by_id[car_id]
        offset = float(row["lateral_offset_m"])
        if not isfinite(offset):
            raise ValueError("V466 lateral offsets must be finite")
        runtime_rows.append(RuntimeCarStateV158(
            car_id=car_id,
            lap=int(row["lap"]),
            distance_m=float(row["distance_m"]),
            speed_kmh=float(row["speed_kmh"]),
            throttle_pct=float(row.get("throttle_pct", 0.0)),
            brake_pct=float(row.get("brake_pct", 0.0)),
            lateral_error_m=float(row.get("lateral_error_m", 0.0)),
            lateral_offset_m=offset,
        ))
    ingress.record_snapshot(RuntimeSnapshotV158(float(timestamp_s), tuple(runtime_rows)))
    result = ingress.resolve_and_publish(race_laps=race_laps)
    return {
        "version": "V466", "forwarded": True,
        "lateral_position_available": True,
        "duels_resolved": int(result.get("duels_resolved", 0)),
        "signals_validated": int(result.get("signals_validated", 0)),
        "resolution": result,
    }


__all__ = ["forward_explicit_lateral_snapshot_v466"]
