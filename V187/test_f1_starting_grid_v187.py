import pytest
from f1_starting_grid_v187 import build_starting_grid_v187, StartingGridV187, StartingGridSlotV187

IDS = tuple(f"C{i:02d}" for i in range(18))

def test_builds_exact_grid_in_qualifying_order():
    order = tuple(reversed(IDS))
    grid = build_starting_grid_v187(order, IDS)
    assert [(s.position, s.car_id) for s in grid.slots] == list(enumerate(order, 1))

def test_grid_is_independent_of_expected_roster_order():
    grid = build_starting_grid_v187(IDS, tuple(reversed(IDS)))
    assert grid.slots[0].car_id == IDS[0]

@pytest.mark.parametrize("order", [IDS[:-1], IDS + ("C18",), IDS[:-1] + (IDS[0],)])
def test_rejects_missing_extra_or_duplicate_qualifying_car(order):
    with pytest.raises(ValueError):
        build_starting_grid_v187(order, IDS)

def test_rejects_duplicate_grid_positions():
    grid = StartingGridV187(tuple(
        StartingGridSlotV187(1 if i == 2 else i, car)
        for i, car in enumerate(IDS, 1)
    ))
    with pytest.raises(ValueError):
        grid.validate(IDS)

def test_rejects_unknown_roster_member():
    order = IDS[:-1] + ("UNKNOWN",)
    with pytest.raises(ValueError):
        build_starting_grid_v187(order, IDS)

def test_rejects_non_qualifying_source():
    grid = StartingGridV187(tuple(StartingGridSlotV187(i, car) for i, car in enumerate(IDS, 1)), "MANUAL")
    with pytest.raises(ValueError):
        grid.validate(IDS)
