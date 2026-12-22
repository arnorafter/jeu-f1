import json
import math
from pathlib import Path
import pytest

from V162.f1_geometry_speed_profile_v162 import (
    derive_speed_profile_v162, build_dataset_profiles_v162,
)


def circle(radius=100.0, count=40):
    return [(radius*math.cos(2*math.pi*i/count),
             radius*math.sin(2*math.pi*i/count)) for i in range(count)]


def test_circle_speed_limit_tracks_curvature_and_cap():
    length, profile = derive_speed_profile_v162(
        circle(), max_lateral_accel_mps2=20.0, max_speed_kmh=300.0,
        smoothing_radius_points=1)
    assert length == pytest.approx(2*math.pi*100, rel=0.01)
    assert len(profile) == 40
    expected = math.sqrt(20.0/0.01)*3.6
    assert all(p.speed_limit_kmh == pytest.approx(expected, rel=0.03)
               for p in profile)


def test_tighter_curve_has_lower_limit_than_wide_curve():
    _, wide = derive_speed_profile_v162(
        circle(200), max_lateral_accel_mps2=20, max_speed_kmh=320)
    _, tight = derive_speed_profile_v162(
        circle(50), max_lateral_accel_mps2=20, max_speed_kmh=320)
    assert max(p.speed_limit_kmh for p in tight) < max(p.speed_limit_kmh for p in wide)


def test_straight_like_closed_polygon_is_capped():
    points = [(0, 0), (100, 0), (200, 0), (200, 100), (0, 100)]
    _, profile = derive_speed_profile_v162(
        points, max_lateral_accel_mps2=15, max_speed_kmh=280,
        smoothing_radius_points=0)
    assert all(0 < p.speed_limit_kmh <= 280 for p in profile)


def test_rejects_degenerate_geometry_and_bad_parameters():
    with pytest.raises(ValueError):
        derive_speed_profile_v162([(0, 0), (0, 0), (1, 0)],
                                  max_lateral_accel_mps2=10, max_speed_kmh=300)
    with pytest.raises(ValueError):
        derive_speed_profile_v162(circle(), max_lateral_accel_mps2=0,
                                  max_speed_kmh=300)


def test_dataset_keeps_modelled_provenance_and_all_tracks():
    dataset = {"source": "test", "tracks": [
        {"circuit": "Test", "file": "test", "point_count": 40,
         "points": circle()}]}
    result = build_dataset_profiles_v162(
        dataset, max_lateral_accel_mps2=18, max_speed_kmh=300)
    assert result["provenance"] == "MODELLED_GEOMETRY_NOT_EMPIRICAL"
    assert result["track_count"] == 1
    assert result["tracks"][0]["point_count"] == 40


def test_rejects_point_count_mismatch():
    dataset = {"tracks": [{"circuit": "Test", "point_count": 4,
                           "points": circle()}]}
    with pytest.raises(ValueError):
        build_dataset_profiles_v162(
            dataset, max_lateral_accel_mps2=18, max_speed_kmh=300)


def test_imported_tumftm_dataset_generates_all_twelve_profiles():
    root = Path(__file__).resolve().parents[1]
    dataset = json.loads((root / "V141" / "tumftm_track_centerlines_v141.json")
                         .read_text(encoding="utf-8"))
    result = build_dataset_profiles_v162(
        dataset, max_lateral_accel_mps2=18.0, max_speed_kmh=330.0,
        smoothing_radius_points=2)
    assert result["track_count"] == 12
    assert result["provenance"] == "MODELLED_GEOMETRY_NOT_EMPIRICAL"
    for track in result["tracks"]:
        assert track["point_count"] >= 3
        assert track["circuit_length_m"] > 1000
        assert track["speed_points"][0]["distance_m"] == 0
        assert all(0 < p["speed_limit_kmh"] <= 330
                   for p in track["speed_points"])
