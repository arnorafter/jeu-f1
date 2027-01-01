from __future__ import annotations

import unittest

from V393.track_frame_duel_geometry_v393 import TrackGeometryV393
from V454.track_geometry_source_adapter_v454 import load_track_geometry_v454


class TrackGeometrySourceAdapterV454Tests(unittest.TestCase):
    def test_loads_monza_with_explicit_track_widths(self):
        geometry, metadata = load_track_geometry_v454("Monza")
        self.assertIsInstance(geometry, TrackGeometryV393)
        self.assertEqual(metadata["quality_status"], "accepted_for_pilot")
        self.assertTrue(metadata["track_widths_explicit"])
        self.assertGreater(metadata["point_count"], 1000)
        self.assertTrue(all(p.width_left_m > 0 and p.width_right_m > 0
                            for p in geometry.points))

    def test_loads_united_states_with_explicit_track_widths(self):
        geometry, metadata = load_track_geometry_v454("États-Unis")
        self.assertEqual(metadata["quality_status"], "accepted_for_pilot")
        self.assertEqual(len(geometry.points), metadata["point_count"])

    def test_rejects_unreviewed_circuit(self):
        with self.assertRaisesRegex(ValueError, "not_audited"):
            load_track_geometry_v454("Canada")

    def test_rejects_known_geometry_mismatch(self):
        with self.assertRaisesRegex(ValueError, "rejected_geometry_mismatch"):
            load_track_geometry_v454("Abu Dhabi")

    def test_rejects_pending_hockenheim_promotion(self):
        with self.assertRaisesRegex(ValueError, "candidate_duel_geometry_passed_pending_runtime_validation"):
            load_track_geometry_v454("Hockenheim")


    def test_loaded_monza_geometry_flows_into_v451_four_wheel_audit(self):
        # Synthetic motion/dimensions are test fixtures only; the track geometry
        # itself is loaded unchanged from the approved V393 source dataset.
        from V161.f1_time_step_motion_engine_v161 import (
            CarDynamicsV161, TrackProfileV161, TrackSpeedPointV161,
            simulate_motion_v161,
        )
        from V377.lateral_motion_v377 import LateralTargetV377
        from V451.time_step_four_wheel_runtime_adapter_v451 import (
            audit_time_step_four_wheel_limits_v451,
        )

        track, metadata = load_track_geometry_v454("Monza")
        ids = tuple(f"C{i:02d}" for i in range(18))
        speed_profile = TrackProfileV161(track.circuit_length_m, [
            TrackSpeedPointV161(0.0, 180.0),
            TrackSpeedPointV161(track.circuit_length_m / 3.0, 180.0),
            TrackSpeedPointV161(2.0 * track.circuit_length_m / 3.0, 180.0),
        ])
        cars = [
            CarDynamicsV161(
                cid, 5.0, 8.0, 220.0, initial_speed_kmh=120.0,
                initial_distance_m=100.0 + index * 12.0,
            )
            for index, cid in enumerate(ids)
        ]
        motion = simulate_motion_v161(
            speed_profile, cars, duration_s=0.2, dt_s=0.1
        )
        targets = {
            cid: (LateralTargetV377(0.0, 0.0),) for cid in ids
        }
        result = audit_time_step_four_wheel_limits_v451(
            motion, track, targets,
            {cid: 1.0 for cid in ids},
            attacker_id=ids[0], defender_id=ids[1],
            vehicle_length_m_by_car={cid: 4.5 for cid in ids},
            vehicle_width_m_by_car={cid: 2.0 for cid in ids},
            wheelbase_m_by_car={ids[0]: 2.8, ids[1]: 2.8},
            axle_track_width_m_by_car={ids[0]: 1.6, ids[1]: 1.6},
        )
        self.assertEqual(metadata["quality_status"], "accepted_for_pilot")
        self.assertEqual(result.checked_timestamps, len(motion.frames))
        self.assertIsNotNone(result.wheel_audit)
        self.assertEqual(result.wheel_audit.checked_car_frames, len(motion.frames) * 2)


if __name__ == "__main__":
    unittest.main()
