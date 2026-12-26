import pytest

from f1_start_procedure_v210 import evaluate_start_v210
from f1_starting_grid_v187 import StartingGridSlotV187, StartingGridV187
from f1_start_incident_evidence_v217 import (
    StartIncidentObservationV217,
    record_start_incidents_v217,
)

IDS = tuple(f"CAR-{i:02d}" for i in range(1, 19))
GRID = StartingGridV187(tuple(
    StartingGridSlotV187(position=i, car_id=car_id)
    for i, car_id in enumerate(IDS, 1)
))


def start_result():
    signal = evaluate_start_v210(
        GRID,
        IDS,
        player_car_id=IDS[0],
        seed=20261226,
        formation_lap_status="COMPLETED",
        movement_timestamps_s={
            car_id: 20.0 + index / 100.0
            for index, car_id in enumerate(IDS)
        },
    )
    return signal


def test_v217_records_explicit_incidents_in_timestamp_order_without_effects():
    start = start_result()
    observations = (
        StartIncidentObservationV217(
            "evt-02", "OBSERVED_CONTACT", 18.4, (IDS[3], IDS[1]),
            "TRACK_MARSHAL_REPORT", "Contact reported; no consequence inferred.",
        ),
        StartIncidentObservationV217(
            "evt-01", "OBSERVED_STOP", 17.9, (IDS[0],),
            "RACE_CONTROL_FEED", "Car stopped at the start; cause unclassified.",
        ),
    )
    result = record_start_incidents_v217(GRID, IDS, start, observations)

    assert tuple(item.event_id for item in result.observations) == ("evt-01", "evt-02")
    assert result.observations[1].affected_car_ids == (IDS[1], IDS[3])
    assert result.lights_out_timestamp_s == start.signal.lights_out_timestamp_s
    assert result.effects_applied is False
    assert result.incident_policy_status == "OBSERVATIONS_RECORDED_NO_VALIDATED_EFFECT_POLICY"
    assert result.provenance == "EXPLICIT_EXTERNAL_INCIDENT_EVIDENCE_NO_SYNTHETIC_INCIDENTS"


def test_v217_empty_observations_do_not_generate_an_incident():
    result = record_start_incidents_v217(GRID, IDS, start_result(), ())
    assert result.observations == ()
    assert result.effects_applied is False


def test_v217_rejects_duplicate_event_ids():
    item = StartIncidentObservationV217("evt", "OBSERVED_STOP", 18.0, (), "SOURCE")
    with pytest.raises(ValueError, match="event IDs must be unique"):
        record_start_incidents_v217(GRID, IDS, start_result(), (item, item))


def test_v217_rejects_unknown_affected_car():
    item = StartIncidentObservationV217("evt", "OBSERVED_STOP", 18.0, ("CAR-99",), "SOURCE")
    with pytest.raises(ValueError, match="belong to the exact 18-car grid"):
        record_start_incidents_v217(GRID, IDS, start_result(), (item,))


@pytest.mark.parametrize("timestamp", [True, "18.0", float("nan"), float("inf"), -0.1])
def test_v217_rejects_invalid_incident_timestamps(timestamp):
    item = StartIncidentObservationV217("evt", "OBSERVED_STOP", timestamp, (), "SOURCE")
    with pytest.raises(ValueError, match="timestamp"):
        record_start_incidents_v217(GRID, IDS, start_result(), (item,))


def test_v217_requires_complete_start_procedure_evidence():
    from dataclasses import replace
    incomplete = replace(start_result(), car_assessments=start_result().car_assessments[:-1])
    with pytest.raises(ValueError, match="exact 18 grid cars"):
        record_start_incidents_v217(GRID, IDS, incomplete, ())


def test_v217_rejects_noncanonical_observation_objects():
    with pytest.raises(ValueError, match="StartIncidentObservationV217"):
        record_start_incidents_v217(GRID, IDS, start_result(), ({"event": "stop"},))


@pytest.mark.parametrize("affected", [None, "CAR-01"])
def test_v217_rejects_malformed_affected_car_collection(affected):
    item = StartIncidentObservationV217("evt", "OBSERVED_STOP", 18.0, affected, "SOURCE")
    with pytest.raises(ValueError, match="affected_car_ids must be a sequence"):
        record_start_incidents_v217(GRID, IDS, start_result(), (item,))
