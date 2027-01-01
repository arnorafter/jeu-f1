"""V458 — strict bridge from V451/V448 physical duel audits into V261.

Only completed, timestamped two-car V451 audit results can activate a duel.
No lap-time gap, inferred position, or hand-authored car pair is accepted.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any


def _field(value: Any, name: str, default=None):
    return value.get(name, default) if isinstance(value, Mapping) else getattr(value, name, default)


def normalize_duel_audits_v458(
    audits: Sequence[Any], *, known_car_ids: Sequence[str],
) -> tuple[tuple[tuple[str, str], ...], tuple[dict[str, Any], ...]]:
    """Validate V451 records and return active duel pairs plus compact wheel verdicts."""
    if isinstance(audits, (str, bytes)) or not isinstance(audits, Sequence):
        raise ValueError("V458 duel audits must be a sequence")
    known = set(known_car_ids)
    if len(known) != len(tuple(known_car_ids)) or len(known) != 18:
        raise ValueError("V458 requires the 18 known race car IDs")
    pairs: list[tuple[str, str]] = []
    summaries: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    for record in audits:
        attacker = _field(record, "attacker_id")
        defender = _field(record, "defender_id")
        if not isinstance(attacker, str) or not isinstance(defender, str):
            raise ValueError("V458 audit requires attacker_id and defender_id")
        if attacker == defender or attacker not in known or defender not in known:
            raise ValueError("V458 audit references invalid duel participants")
        pair = tuple(sorted((attacker, defender)))
        if pair in seen:
            raise ValueError("V458 duplicate duel audit")
        seen.add(pair)
        status = _field(record, "status")
        checked = _field(record, "checked_timestamps", 0)
        wheel_audit = _field(record, "wheel_audit")
        if type(checked) is not int or checked < 2:
            raise ValueError("V458 requires at least two checked physical timestamps")
        if status not in ("PASS", "FAIL_TWO_OR_MORE_WHEELS_OUT"):
            raise ValueError("V458 refuses incomplete or unassessable wheel audits")
        if wheel_audit is None:
            raise ValueError("V458 requires the underlying V448 wheel audit")
        violation_count = _field(wheel_audit, "violation_count")
        sampled_passed = _field(wheel_audit, "sampled_rule_passed")
        if type(violation_count) is not int or violation_count < 0 or type(sampled_passed) is not bool:
            raise ValueError("V458 malformed V448 wheel verdict")
        if (status == "PASS") != sampled_passed:
            raise ValueError("V458 V451 and V448 wheel verdicts disagree")
        if (status == "PASS" and violation_count != 0) or (status != "PASS" and violation_count == 0):
            raise ValueError("V458 inconsistent two-wheel violation count")
        pairs.append(pair)
        summaries.append({
            "attacker_id": attacker, "defender_id": defender,
            "status": status, "checked_timestamps": checked,
            "violation_count": violation_count,
            "rule": "ONE_WHEEL_OUT_TOLERATED_TWO_OR_MORE_VIOLATION",
        })
    return tuple(pairs), tuple(summaries)


__all__ = ["normalize_duel_audits_v458"]
