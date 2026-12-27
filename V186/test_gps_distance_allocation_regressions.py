"""Regression tests for the V186 GPS distance/synchronization corrections."""
import numpy as np

from V186.telemetry_geometry_pipeline_v186 import (
    OPENF1_GPS_XY_TO_GEOMETRY_SCALE,
    openf1_gps_xy_to_geometry_units,
    synchronize_car_data_to_gps_with_mask,
    split_interval_at_boundaries,
)


def test_openf1_xy_scale_is_explicit_and_applied_once():
    raw = np.array([[1000.0, -250.0], [2000.0, 500.0]])
    converted = openf1_gps_xy_to_geometry_units(raw)
    assert OPENF1_GPS_XY_TO_GEOMETRY_SCALE == 0.1
    np.testing.assert_allclose(converted, raw * 0.1)


def test_gps_sync_rejects_interpolation_across_gap_over_075s():
    car_t = [0.25, 0.75, 1.25]
    gps_t = [0.0, 0.5, 1.5, 2.0]
    gps_s = [0.0, 5.0, 15.0, 20.0]
    values, valid = synchronize_car_data_to_gps_with_mask(
        car_t, gps_t, gps_s, max_gps_gap_s=0.75
    )
    assert valid.tolist() == [True, False, False]
    assert np.isfinite(values[0])
    assert np.isnan(values[1:]).all()


def test_gps_interval_distance_is_conserved_when_split():
    pieces = split_interval_at_boundaries(
        s0_m=100.0,
        s1_m=180.0,
        distance_m=80.0,
        boundaries_m=[120.0, 150.0],
        track_length_m=1000.0,
    )
    assert [round(p["distance_m"], 8) for p in pieces] == [20.0, 30.0, 30.0]
    assert abs(sum(p["distance_m"] for p in pieces) - 80.0) < 1e-9
