import pytest

import test_f1_incident_aware_race_orchestration_v218 as base
from f1_start_incident_evidence_v217 import StartIncidentObservationV217
import f1_incident_preflight_v219 as v219


def observation(event_id="E1", affected=None, timestamp=2.0):
    return StartIncidentObservationV217(
        event_id, "OBSERVED_CONTACT", timestamp,
        tuple(affected or (base.base.IDS[0],)), "RACE_CONTROL",
    )


def test_v219_preflight_normalizes_order_and_preserves_facts():
    rows = (observation("E2", timestamp=4), observation("E1", timestamp=2))
    result = v219.validate_incident_input_v219(base.base.IDS, rows)
    assert [row.event_id for row in result] == ["E1", "E2"]
    assert result[0].affected_car_ids == (base.base.IDS[0],)


@pytest.mark.parametrize("bad", [
    (observation("DUP"), observation("DUP")),
    (observation(affected=("UNKNOWN",))),
    (observation(timestamp=float("nan")),),
    (observation(timestamp=True),),
])
def test_v219_rejects_bad_evidence_before_race(monkeypatch, bad):
    called = {"value": False}
    def forbidden(*args, **kwargs):
        called["value"] = True
        raise AssertionError("race orchestration must not start for invalid evidence")
    monkeypatch.setattr(v219, "run_formation_race_with_incidents_v218", forbidden)
    with pytest.raises(ValueError):
        v219.run_formation_race_with_incidents_v219(
            expected_car_ids=base.base.IDS, incident_observations=bad
        )
    assert called["value"] is False


def test_v219_valid_input_delegates_to_existing_orchestration(monkeypatch):
    sentinel = object()
    seen = {}
    def capture(*args, **kwargs):
        seen["observations"] = kwargs["incident_observations"]
        return sentinel
    monkeypatch.setattr(v219, "run_formation_race_with_incidents_v218", capture)
    result = v219.run_formation_race_with_incidents_v219(
        expected_car_ids=base.base.IDS,
        incident_observations=(observation(),),
    )
    assert result is sentinel
    assert len(seen["observations"]) == 1
