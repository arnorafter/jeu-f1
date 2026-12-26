import pytest

import test_f1_formation_race_orchestration_v216 as base
from f1_start_procedure_v210 import build_start_signal_v210
from f1_start_incident_evidence_v217 import StartIncidentObservationV217
from f1_incident_aware_race_orchestration_v218 import run_formation_race_with_incidents_v218


def args_for_v218():
    cars = base.aligned_cars()
    config = base.race_config(cars)
    signal = build_start_signal_v210(seed=42)
    return dict(
        cars=cars,
        race_config=config,
        gp="Abu Dhabi",
        grid=base.GRID,
        expected_car_ids=base.IDS,
        motion_run=base.motion_run(),
        track_length_m=base.TRACK_M,
        grid_gaps_m=(10.0,) * 17,
        max_duration_s=101.0,
        player_car_id=base.IDS[0],
        seed=42,
        movement_timestamps_s={
            car_id: signal.lights_out_timestamp_s + 0.25 + i / 1000.0
            for i, car_id in enumerate(base.IDS)
        },
    )


def test_v218_attaches_incidents_to_full_race_without_changing_classification():
    args = args_for_v218()
    incident = StartIncidentObservationV217(
        "START-001", "OBSERVED_CONTACT", 18.5,
        (base.IDS[2], base.IDS[4]), "RACE_CONTROL",
        "Observed contact; no consequence inferred.",
    )
    result = run_formation_race_with_incidents_v218(
        **args, incident_observations=(incident,)
    )
    baseline = base.run(movement_timestamps_s=args["movement_timestamps_s"])

    assert len(result.race.integrated_race.result.final_standings) == 18
    assert result.start_incidents.observations == (incident,)
    assert result.start_incidents.effects_applied is False
    assert result.race.classification.final_order == baseline.classification.final_order
    assert result.race.classification.applied_penalties == baseline.classification.applied_penalties
    assert result.integration_status == "V91_V216_FORMATION_RACE_WITH_V217_INCIDENT_EVIDENCE"


def test_v218_empty_incident_input_does_not_create_events():
    result = run_formation_race_with_incidents_v218(**args_for_v218())
    assert result.start_incidents.observations == ()
    assert result.start_incidents.effects_applied is False


def test_v218_rejects_incident_for_unknown_car_without_altering_race():
    incident = StartIncidentObservationV217(
        "START-002", "OBSERVED_STOP", 18.5,
        ("CAR-99",), "RACE_CONTROL",
    )
    with pytest.raises(ValueError, match="exact 18-car grid"):
        run_formation_race_with_incidents_v218(
            **args_for_v218(), incident_observations=(incident,)
        )
