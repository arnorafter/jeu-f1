"""V460 — simple game-first rules for the live race session."""
from __future__ import annotations
from collections.abc import Mapping
from typing import Any

def summarize_race_rules_v460(wheel_audit: Mapping[str, Any]) -> dict[str, Any]:
    """Summarize engine-decided overtakes and the separate four-wheel rule."""
    if not isinstance(wheel_audit, Mapping):
        raise ValueError("V460 wheel audit must be a mapping")
    checked = wheel_audit.get("duels_checked", 0)
    results = wheel_audit.get("results", ())
    if type(checked) is not int or checked < 0:
        raise ValueError("V460 duels_checked must be a non-negative integer")
    if not isinstance(results, (list, tuple)) or len(results) != checked:
        raise ValueError("V460 results must match duels_checked")
    violations = 0
    for result in results:
        if not isinstance(result, Mapping):
            raise ValueError("V460 audit result must be a mapping")
        count, status = result.get("violation_count"), result.get("status")
        if type(count) is not int or count < 0:
            raise ValueError("V460 violation_count must be non-negative")
        if status not in ("PASS", "FAIL_TWO_OR_MORE_WHEELS_OUT"):
            raise ValueError("V460 audit status is not assessable")
        if (status == "PASS") != (count == 0):
            raise ValueError("V460 status and violation count disagree")
        violations += count
    return {
        "version": "V460",
        "overtakes": "DECIDED_BY_V101_RACE_TIMING_AND_CLASSIFICATION",
        "collision_simulation": False,
        "track_limits": "ONE_WHEEL_OUT_TOLERATED_TWO_OR_MORE_WHEELS_OUT_IS_A_VIOLATION",
        "duels_checked": checked,
        "track_limit_violation_samples": violations,
        "lateral_priority_model": "NO_SEPARATE_COMPLEX_SIMULATION",
    }

__all__ = ["summarize_race_rules_v460"]