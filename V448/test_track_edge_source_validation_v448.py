"""V448 source-backed track-edge acceptance tests."""
import math
import unittest

from V393.track_frame_duel_geometry_v393 import TrackCentrelinePointV393, TrackGeometryV393
from V448.track_edge_source_validation_v448 import (
    TrackEdgePointV448, TrackEdgeSourceV448, validate_track_edges_v448,
)


def fixture(count=400):
    radius = 50.0
    length = 2 * math.pi * radius
    centre = tuple(
        TrackCentrelinePointV393(
            length * i / count,
            radius * math.cos(2 * math.pi * i / count),
            radius * math.sin(2 * math.pi * i / count),
        )
        for i in range(count)
    )
    left, right = [], []
    for p in centre:
        angle = p.distance_m / radius
        # Positive right of travel points radially outward on this CCW circle.
        nx, ny = math.cos(angle), math.sin(angle)
        left.append(TrackEdgePointV448(p.distance_m, p.x_m - 5 * nx, p.y_m - 5 * ny))
        right.append(TrackEdgePointV448(p.distance_m, p.x_m + 6 * nx, p.y_m + 6 * ny))
    source = TrackEdgeSourceV448(
        "Circuit operator", "survey.dwg", "2026-10-01", "Current GP layout",
        "EPSG:XXXX documented local metric CRS", "m", "painted white-line edge",
        "written non-commercial permission", "a" * 64,
    )
    return TrackGeometryV393(length, centre), tuple(left), tuple(right), source


class V448Tests(unittest.TestCase):
    def test_accepts_station_matched_source_edges_and_preserves_asymmetry(self):
        centre, left, right, source = fixture()
        accepted = validate_track_edges_v448(centre, left, right, source)
        self.assertTrue(accepted.production_ready)
        self.assertAlmostEqual(accepted.minimum_width_left_m, 5.0, delta=0.02)
        self.assertAlmostEqual(accepted.minimum_width_right_m, 6.0, delta=0.02)
        self.assertEqual(len(accepted.geometry.points), len(centre.points))
        self.assertEqual(accepted.provenance, "SOURCE_DERIVED_METRIC_LEFT_RIGHT_TRACK_EDGE_POLYLINES")

    def test_rejects_missing_provenance(self):
        centre, left, right, source = fixture()
        invalid = TrackEdgeSourceV448(
            "", source.source_file, source.revision_date, source.layout_name,
            source.coordinate_reference_system, source.units,
            source.boundary_definition, source.licence, source.sha256,
        )
        with self.assertRaises(ValueError):
            validate_track_edges_v448(centre, left, right, invalid)

    def test_rejects_nominal_or_wrong_unit_width_data(self):
        centre, left, right, source = fixture()
        invalid = TrackEdgeSourceV448(
            source.issuing_body, source.source_file, source.revision_date,
            source.layout_name, source.coordinate_reference_system, "ft",
            source.boundary_definition, source.licence, source.sha256,
        )
        with self.assertRaises(ValueError):
            validate_track_edges_v448(centre, left, right, invalid)

    def test_rejects_edges_on_wrong_side_of_travel(self):
        centre, left, right, source = fixture()
        with self.assertRaises(ValueError):
            validate_track_edges_v448(centre, right, left, source)

    def test_rejects_coarse_sampling(self):
        centre, left, right, source = fixture(count=100)
        with self.assertRaises(ValueError):
            validate_track_edges_v448(centre, left, right, source)


if __name__ == "__main__":
    unittest.main(verbosity=2)
