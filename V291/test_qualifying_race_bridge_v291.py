from dataclasses import dataclass
from types import SimpleNamespace
from unittest.mock import patch
import sys

import pytest

from V290.qualifying_grid_v290 import build_qualifying_grid_v290
from V291.qualifying_race_bridge_v291 import run_qualifying_grid_into_race_v291

ROSTER = [
    {"driver": f"CAR-{i:02d}", "team": f"team-{(i - 1) // 3 + 1}"}
    for i in range(1, 19)
]


def observed(session, i, lap, completed):
    return {
        "attempt_id": f"{session}-{i}",
        "driver_id": ROSTER[i - 1]["driver"],
        "lap_time_s": lap,
        "sector_times_s": [20.0, 40.0, lap - 60.0],
        "completed_at_s": completed,
    }


def qualifying_result():
    q1 = [observed("Q1", i, 80.0 + (19 - i) / 100, float(i)) for i in range(1, 19)]
    q1_order = [row["driver_id"] for row in sorted(q1, key=lambda row: row["lap_time_s"])]
    q2 = [
        {
            "attempt_id": f"Q2-{i}",
            "driver_id": driver,
            "lap_time_s": 78.0 + i / 100,
            "sector_times_s": [20.0, 40.0, 18.0 + i / 100],
            "completed_at_s": 100.0 + i,
        }
        for i, driver in enumerate(q1_order[:9], start=1)
    ]
    return build_qualifying_grid_v290(ROSTER, q1, q2)


@dataclass(frozen=True)
class DummyCar:
    car_id: str


@dataclass(frozen=True)
class DummyRaceConfig:
    starting_order: tuple[str, ...] = ()


def test_v291_passes_exact_qualifying_order_to_v216_without_reordering():
    result = qualifying_result()
    cars = tuple(DummyCar(row["driver"]) for row in ROSTER)
    captured = {}

    def fake_v216(**kwargs):
        captured.update(kwargs)
        return {"race_engine_called": True, "starting_order": kwargs["expected_car_ids"]}

    fake_module = SimpleNamespace(run_formation_then_race_v216=fake_v216)
    with patch.dict(sys.modules, {"V216.f1_formation_race_orchestration_v216": fake_module}):
        bridge = run_qualifying_grid_into_race_v291(
            result, cars, DummyRaceConfig(), "Abu Dhabi", object(),
            track_length_m=10000.0, grid_gaps_m=[10.0] * 17,
            max_duration_s=101.0, player_car_id="CAR-01", seed=42,
            movement_timestamps_s={car.car_id: 1.0 for car in cars},
        )

    expected = tuple(row["driver"] for row in result["grid"])
    assert bridge.starting_order == expected
    assert tuple(slot.car_id for slot in bridge.starting_grid.slots) == expected
    assert captured["expected_car_ids"] == expected
    assert captured["race_config"].starting_order == expected
    assert captured["grid"].slots[0].car_id == expected[0]
    assert captured["grid"].slots[-1].car_id == expected[-1]
    assert bridge.race_result["race_engine_called"] is True


def test_v291_refuses_non_v290_or_non_chronological_qualifying_result():
    result = qualifying_result()
    with pytest.raises(ValueError, match="V290"):
        run_qualifying_grid_into_race_v291(
            {**result, "version": "V289"}, (), DummyRaceConfig(), "Abu Dhabi", object(),
            track_length_m=10000.0, grid_gaps_m=[10.0] * 17, max_duration_s=101.0,
            player_car_id="CAR-01", seed=1, movement_timestamps_s={},
        )
    with pytest.raises(ValueError, match="chronological"):
        run_qualifying_grid_into_race_v291(
            {**result, "tie_policy": "reject_equal_times"}, (), DummyRaceConfig(), "Abu Dhabi", object(),
            track_length_m=10000.0, grid_gaps_m=[10.0] * 17, max_duration_s=101.0,
            player_car_id="CAR-01", seed=1, movement_timestamps_s={},
        )


def test_v291_refuses_duplicate_or_incomplete_grid_and_wrong_car_roster():
    result = qualifying_result()
    duplicate = {**result, "grid": [dict(row) for row in result["grid"]]}
    duplicate["grid"][1]["driver"] = duplicate["grid"][0]["driver"]
    with pytest.raises(ValueError, match="duplicate"):
        run_qualifying_grid_into_race_v291(
            duplicate, (), DummyRaceConfig(), "Abu Dhabi", object(),
            track_length_m=10000.0, grid_gaps_m=[10.0] * 17, max_duration_s=101.0,
            player_car_id="CAR-01", seed=1, movement_timestamps_s={},
        )
    with pytest.raises(ValueError, match="exact 18 qualifying grid IDs"):
        run_qualifying_grid_into_race_v291(
            result, tuple(DummyCar(f"OTHER-{i}") for i in range(18)),
            DummyRaceConfig(), "Abu Dhabi", object(), track_length_m=10000.0,
            grid_gaps_m=[10.0] * 17, max_duration_s=101.0, player_car_id="CAR-01",
            seed=1, movement_timestamps_s={},
        )


def test_v291_executes_real_v216_orchestration_end_to_end_with_test_fixtures():
    """Exercise the real V216 race path; all numerical values are isolated test fixtures."""
    from V216.test_f1_formation_race_orchestration_v216 import (
        aligned_cars, race_config, motion_run, TRACK_M,
    )
    from f1_start_procedure_v210 import build_start_signal_v210

    result = qualifying_result()
    cars = aligned_cars()
    config = race_config(cars)
    signal = build_start_signal_v210(seed=42)
    timestamps = {
        car.car_id: signal.lights_out_timestamp_s + 0.25 + i / 1000.0
        for i, car in enumerate(cars)
    }

    bridge = run_qualifying_grid_into_race_v291(
        result, cars, config, "Abu Dhabi", motion_run(),
        track_length_m=TRACK_M, grid_gaps_m=[10.0] * 17,
        max_duration_s=101.0, player_car_id="CAR-01", seed=42,
        movement_timestamps_s=timestamps,
    )

    expected = tuple(row["driver"] for row in result["grid"])
    assert bridge.starting_order == expected
    assert len(bridge.race_result.formation_physics.final_states) == 18
    assert len(bridge.race_result.formation_start.formation_lap.cars) == 18
    assert len(bridge.race_result.integrated_race.result.final_standings) == 18
    assert len(bridge.race_result.classification.classified_race.classification) == 18
    first_lap_positions = {
        row.car_id: row.position_before_lap
        for row in bridge.race_result.integrated_race.result.decisions
        if row.lap == 1
    }
    assert first_lap_positions == {car_id: i for i, car_id in enumerate(expected, 1)}
    assert all(abs(delta) <= 1e-6 for _, delta in bridge.race_result.formation_time_deltas_s)
