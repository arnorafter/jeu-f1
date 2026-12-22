from datetime import datetime, timezone

from V183.multi_circuit_portion_exposure_v183 import CIRCUITS, build_portions, to_timestamp


def test_nine_circuits_match_inventory_names() -> None:
    assert set(CIRCUITS) == {
        "Australia", "Austria", "Barcelona", "Brazil", "Canada",
        "China", "Japan", "Mexico", "Austin",
    }


def test_iso_timestamp_conversion() -> None:
    assert to_timestamp("2024-01-01T00:00:00+00:00") == datetime(2024, 1, 1, tzinfo=timezone.utc).timestamp()


def test_v132_portions_are_mapped_without_losing_indices() -> None:
    source = [
        {"point_start": 0, "point_end": 4, "segment": "slow", "length_m": 120.0, "number": 1},
        {"point_start": 5, "point_end": 9, "segment": "fast", "length_m": 250.0, "number": 2},
    ]
    mapped = build_portions(source)
    assert mapped[0] == {
        "start": 0, "end": 4, "category": "slow", "length_m": 120.0,
        "number": 1, "segment": "slow",
    }
    assert mapped[1]["start"] == 5
    assert mapped[1]["end"] == 9
