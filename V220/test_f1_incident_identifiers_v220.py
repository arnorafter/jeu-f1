import pytest

from f1_start_incident_evidence_v217 import StartIncidentObservationV217
import f1_incident_identifiers_v220 as v220


IDS = tuple(f"CAR-{i:02d}" for i in range(1, 19))


def observation(affected):
    return StartIncidentObservationV217(
        "EVENT-1", "OBSERVED_CONTACT", 1.0, affected, "RACE_CONTROL"
    )


@pytest.mark.parametrize("ids", [
    tuple([*IDS[:-1], 17]),
    tuple([*IDS[:-1], ""]),
    "not-a-grid",
])
def test_v220_rejects_malformed_grid_identifiers(ids):
    with pytest.raises(ValueError, match="V220"):
        v220.validate_incident_identifiers_v220(ids, ())


@pytest.mark.parametrize("affected", [
    ("CAR-01", 7),
    ("CAR-01", ""),
    "CAR-01",
])
def test_v220_rejects_malformed_affected_identifiers(affected):
    with pytest.raises(ValueError, match="V220"):
        v220.validate_incident_identifiers_v220(IDS, (observation(affected),))


def test_v220_accepts_valid_identifiers_and_preserves_observation():
    row = observation(("CAR-02", "CAR-01"))
    result = v220.validate_incident_identifiers_v220(IDS, (row,))
    assert result[0].affected_car_ids == ("CAR-01", "CAR-02")
    assert result[0].event_id == "EVENT-1"
