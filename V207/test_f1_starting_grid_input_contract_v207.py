import pytest

from f1_starting_grid_v187 import StartingGridV187, StartingGridSlotV187
from f1_starting_grid_input_contract_v207 import build_starting_grid_v207, validate_starting_grid_v207

IDS = tuple(f"C{i:02d}" for i in range(18))


def test_v207_preserves_qualifying_order_without_reordering():
    order = tuple(reversed(IDS))
    grid = build_starting_grid_v207(order, IDS)
    assert tuple(slot.car_id for slot in grid.slots) == order
    validate_starting_grid_v207(grid, IDS)


@pytest.mark.parametrize("bad", [None, "C00", IDS[:-1], IDS + ("C18",)])
def test_v207_rejects_malformed_roster_sequence(bad):
    with pytest.raises(ValueError):
        build_starting_grid_v207(IDS, bad)


@pytest.mark.parametrize("bad", [
    IDS[:-1] + (None,),
    IDS[:-1] + (7,),
    IDS[:-1] + (" ",),
    IDS[:-1] + (" C17",),
])
def test_v207_rejects_invalid_car_id_values(bad):
    with pytest.raises(ValueError):
        build_starting_grid_v207(bad, IDS)


def test_v207_rejects_duplicate_ids_and_roster_mismatch():
    duplicate = IDS[:-1] + (IDS[0],)
    with pytest.raises(ValueError, match="unique"):
        build_starting_grid_v207(duplicate, IDS)
    unknown = IDS[:-1] + ("UNKNOWN",)
    with pytest.raises(ValueError, match="match"):
        build_starting_grid_v207(unknown, IDS)


@pytest.mark.parametrize("position", [True, 1.0, "1"])
def test_v207_rejects_non_integer_slot_positions(position):
    slots = list(StartingGridV187(
        tuple(StartingGridSlotV187(i, car) for i, car in enumerate(IDS, 1))
    ).slots)
    slots[0] = StartingGridSlotV187(position, IDS[0])
    grid = StartingGridV187(tuple(slots))
    with pytest.raises(ValueError, match="integers"):
        validate_starting_grid_v207(grid, IDS)


def test_v207_rejects_invalid_grid_car_id_type():
    slots = list(StartingGridV187(
        tuple(StartingGridSlotV187(i, car) for i, car in enumerate(IDS, 1))
    ).slots)
    slots[0] = StartingGridSlotV187(1, None)
    with pytest.raises(ValueError, match="non-empty strings"):
        validate_starting_grid_v207(StartingGridV187(tuple(slots)), IDS)

def test_v207_rejects_non_slot_objects():
    grid = StartingGridV187(tuple([object()] + [
        StartingGridSlotV187(i, car) for i, car in enumerate(IDS[1:], 2)
    ]))
    with pytest.raises(ValueError, match="StartingGridSlotV187 instances"):
        validate_starting_grid_v207(grid, IDS)
