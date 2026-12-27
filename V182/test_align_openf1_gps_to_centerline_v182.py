import numpy as np

from align_openf1_gps_to_centerline_v182 import CIRCUIT_MAP, classify_status, rigid_icp_alignment


def make_closed_track(n: int = 480) -> np.ndarray:
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    radius = 500 + 45 * np.sin(3 * t) + 18 * np.sin(5 * t + 0.4)
    return np.column_stack([radius * np.cos(t), 0.72 * radius * np.sin(t)])


def test_rigid_alignment_recovers_rotation_and_translation() -> None:
    centerline = make_closed_track()
    sample = centerline[::3]
    angle = np.deg2rad(45)
    rotation = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
    gps = (sample - np.array([120.0, -85.0])) @ rotation.T
    result = rigid_icp_alignment(gps, centerline)
    assert result["alignment_rmse_m"] < 0.5
    assert result["centerline_coverage_pct"] > 95.0
    assert result["direction_consistency_pct"] > 95.0


def test_monza_is_included_in_detailed_geometry_alignment_inventory() -> None:
    assert CIRCUIT_MAP["monza"] == "Monza"


def test_length_error_controls_geometry_status() -> None:
    assert classify_status(5.0, 98.0, 99.0, 0.5) == "pass"
    assert classify_status(5.0, 98.0, 99.0, 1.3) == "conditional_layout_check"
    assert classify_status(5.0, 98.0, 99.0, 4.9) == "reject"


def test_alignment_gate_rejects_bad_coverage() -> None:
    assert classify_status(5.0, 90.0, 99.0, 0.5) == "reject"
