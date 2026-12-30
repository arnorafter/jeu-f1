"""Regression tests for the exclusive three-equal-thirds affinity rule."""
import pytest

from V91.f1_integrated_race_engine_v91 import calculate_circuit_affinity_third_gains_v91


@pytest.mark.parametrize(
    "lap_gain, expected_third",
    [(0.30, 0.10), (0.15, 0.05), (0.0, 0.0), (-0.15, -0.05), (-0.30, -0.10)],
)
def test_three_equal_lap_thirds_recompose_exact_validated_gain(lap_gain, expected_third):
    thirds = calculate_circuit_affinity_third_gains_v91(lap_gain)
    assert thirds == pytest.approx((expected_third,) * 3)
    assert sum(thirds) == pytest.approx(lap_gain)


def test_formation_lap_excludes_affinity_from_all_three_thirds():
    assert calculate_circuit_affinity_third_gains_v91(0.30, formation_lap=True) == (0.0, 0.0, 0.0)


@pytest.mark.parametrize("gain", [float("nan"), float("inf"), True])
def test_invalid_affinity_gain_is_rejected(gain):
    with pytest.raises(ValueError):
        calculate_circuit_affinity_third_gains_v91(gain)
