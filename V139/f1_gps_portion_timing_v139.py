"""V139 — derive elapsed time by circuit portion from timestamped GPS projections.

Offline calibration research only; this module never changes production race timing.
"""
from __future__ import annotations

from datetime import datetime
import math
from typing import Any, Sequence


def _seconds(value: Any) -> float:
    if isinstance(value, bool):
        raise ValueError("timestamps must be numeric seconds or timezone-aware ISO-8601")
    if isinstance(value, (int, float)):
        result = float(value)
    elif isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError("timestamps must be valid ISO-8601 values") from exc
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError("ISO-8601 timestamps must include a timezone")
        result = parsed.timestamp()
    else:
        raise ValueError("timestamps must be numeric seconds or timezone-aware ISO-8601")
    if not math.isfinite(result):
        raise ValueError("timestamps must be finite")
    return result


def summarize_gps_portion_timing_v139(
    *, projection_result: dict[str, Any], timestamps: Sequence[Any]
) -> dict[str, Any]:
    """Summarize elapsed GPS sample time by projected portion.

    Each interval is assigned wholly when both endpoints map to one portion;
    otherwise it is split equally between the two endpoint portions. This
    conserves total elapsed time without inventing intermediate positions.
    """
    projections = projection_result.get("projections")
    if not isinstance(projections, list) or len(projections) < 2:
        raise ValueError("projection_result must contain at least two projections")
    if len(timestamps) != len(projections):
        raise ValueError("timestamp count must match projection sample count")

    seconds = [_seconds(value) for value in timestamps]
    if any(right <= left for left, right in zip(seconds, seconds[1:])):
        raise ValueError("timestamps must be strictly increasing")

    portions: dict[int, dict[str, Any]] = {}
    for projection in projections:
        portion = projection.get("portion_index")
        if isinstance(portion, bool) or not isinstance(portion, int) or portion < 0:
            raise ValueError("every projection needs a non-negative integer portion_index")
        entry = portions.setdefault(portion, {"sample_count": 0, "elapsed_s": 0.0})
        entry["sample_count"] += 1

    for index, (left, right) in enumerate(zip(seconds, seconds[1:])):
        duration = right - left
        first = projections[index]["portion_index"]
        second = projections[index + 1]["portion_index"]
        if first == second:
            portions[first]["elapsed_s"] += duration
        else:
            portions[first]["elapsed_s"] += duration / 2.0
            portions[second]["elapsed_s"] += duration / 2.0

    elapsed = seconds[-1] - seconds[0]
    allocated = sum(item["elapsed_s"] for item in portions.values())
    if not math.isclose(allocated, elapsed, rel_tol=1e-10, abs_tol=1e-9):
        raise ArithmeticError("portion timing allocation did not conserve elapsed time")

    return {
        "sample_count": len(projections),
        "portion_count": len(portions),
        "elapsed_s": elapsed,
        "portions": [
            {"portion_index": key, **portions[key]}
            for key in sorted(portions)
        ],
        "allocation_conserves_elapsed_time": True,
        "scope": "offline_calibration_research_only",
        "production_chronos_modified": False,
    }


__all__ = ["summarize_gps_portion_timing_v139"]
