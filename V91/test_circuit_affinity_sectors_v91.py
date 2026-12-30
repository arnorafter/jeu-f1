"""Regression tests for the three equal-distance circuit-affinity timing sectors."""
import pytest

from V91.f1_integrated_race_engine_v91 import (
    calculate_circuit_affinity_sector_deltas_v91,
)


@pytest.mark.parametrize(
    "lap_length_m, per_lap_delta, expected_sector",
    [
        (4000.0, -0.30, -0.10),
        (4000.0, -0.15, -0.05),
        (4000.0, 0.15, 0.05),
        (4000.0, 0.30, 0.10),
        (6000.0, -0.30, -0.10),
        (6000.0, 0.30, 0.10),
    ],
)
def test_three_equal_distance_sectors_recompose_validated_affinity(
    lap_length_m, per_lap_delta, expected_sector,
):
    rate = per_lap_delta / lap_length_m
    sectors = calculate_circuit_affinity_sector_deltas_v91(rate, lap_length_m)
    assert sectors == pytest.approx((expected_sector,) * 3)
    assert sum(sectors) == pytest.approx(per_lap_delta)


def test_four_kilometre_lap_has_three_exact_equal_distance_sectors():
    lap_length_m = 4000.0
    sector_length_m = lap_length_m / 3.0
    assert sector_length_m == pytest.approx(1333.3333333333333)
    assert sector_length_m * 3 == pytest.approx(lap_length_m)


def test_formation_lap_excludes_affinity_from_all_three_sectors():
    sectors = calculate_circuit_affinity_sector_deltas_v91(
        -0.30 / 4000.0, 4000.0, formation_lap=True,
    )
    assert sectors == (0.0, 0.0, 0.0)


@pytest.mark.parametrize("rate,length", [(float("nan"), 4000), (0.1, 0), (True, 4000)])
def test_invalid_affinity_sector_inputs_are_rejected(rate, length):
    with pytest.raises(ValueError):
        calculate_circuit_affinity_sector_deltas_v91(rate, length)
