from dataclasses import dataclass
import pytest

from V458.live_duel_audit_feed_v458 import normalize_duel_audits_v458


@dataclass(frozen=True)
class WheelAudit:
    violation_count: int
    sampled_rule_passed: bool


@dataclass(frozen=True)
class DuelAudit:
    attacker_id: str
    defender_id: str
    status: str
    checked_timestamps: int
    wheel_audit: WheelAudit


IDS = tuple(f"CAR-{i:02d}" for i in range(1, 19))


def test_v451_pass_record_activates_only_its_two_car_duel():
    record = DuelAudit("CAR-01", "CAR-02", "PASS", 12, WheelAudit(0, True))
    pairs, summary = normalize_duel_audits_v458((record,), known_car_ids=IDS)
    assert pairs == (("CAR-01", "CAR-02"),)
    assert summary[0]["status"] == "PASS"
    assert summary[0]["checked_timestamps"] == 12


def test_two_wheels_out_is_retained_as_audited_duel_violation():
    record = DuelAudit(
        "CAR-03", "CAR-04", "FAIL_TWO_OR_MORE_WHEELS_OUT", 8,
        WheelAudit(2, False),
    )
    pairs, summary = normalize_duel_audits_v458((record,), known_car_ids=IDS)
    assert pairs == (("CAR-03", "CAR-04"),)
    assert summary[0]["violation_count"] == 2


def test_one_wheel_out_remains_a_pass_when_v448_reports_no_violation():
    record = DuelAudit("CAR-05", "CAR-06", "PASS", 4, WheelAudit(0, True))
    _, summary = normalize_duel_audits_v458((record,), known_car_ids=IDS)
    assert summary[0]["status"] == "PASS"


@pytest.mark.parametrize("record", [
    DuelAudit("CAR-01", "CAR-02", "NOT_ASSESSABLE", 0, None),
    DuelAudit("CAR-01", "CAR-99", "PASS", 5, WheelAudit(0, True)),
    DuelAudit("CAR-01", "CAR-01", "PASS", 5, WheelAudit(0, True)),
    DuelAudit("CAR-01", "CAR-02", "PASS", 5, WheelAudit(2, False)),
])
def test_v458_rejects_unassessable_or_inconsistent_audits(record):
    with pytest.raises(ValueError):
        normalize_duel_audits_v458((record,), known_car_ids=IDS)


def test_no_audit_means_no_duel_and_no_gap_inference():
    pairs, summary = normalize_duel_audits_v458((), known_car_ids=IDS)
    assert pairs == ()
    assert summary == ()


def test_duplicate_duel_audit_is_rejected():
    record = DuelAudit("CAR-01", "CAR-02", "PASS", 5, WheelAudit(0, True))
    with pytest.raises(ValueError):
        normalize_duel_audits_v458((record, record), known_car_ids=IDS)
