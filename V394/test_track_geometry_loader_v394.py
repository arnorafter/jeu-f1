"""V394 tests for real, pinned circuit geometry and fail-closed quality gates."""
import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V393.track_frame_duel_geometry_v393 import audit_track_frame_duel_v393
from V394.track_geometry_loader_v394 import (
    list_track_geometry_quality_v394, load_track_geometry_v394,
)


class V394Tests(unittest.TestCase):
    def test_only_pilot_accepted_tracks_load_by_default(self):
        for name in ("États-Unis", "Monza"):
            loaded = load_track_geometry_v394(name)
            self.assertEqual(loaded.quality_status, "accepted_for_pilot")
            self.assertGreater(len(loaded.geometry.points), 100)
            self.assertEqual(len(loaded.width_right_m_by_point), len(loaded.geometry.points))
            self.assertEqual(len(loaded.width_left_m_by_point), len(loaded.geometry.points))

    def test_unaudited_geometry_requires_research_opt_in(self):
        with self.assertRaises(ValueError):
            load_track_geometry_v394("Canada")
        loaded = load_track_geometry_v394("Canada", allow_unvalidated=True)
        self.assertEqual(loaded.quality_status, "not_audited")

    def test_rejected_layouts_remain_blocked_but_locked_imola_is_available(self):
        with self.assertRaises(ValueError):
            load_track_geometry_v394("Abu Dhabi", allow_unvalidated=True)
        imola = load_track_geometry_v394("Imola")
        self.assertEqual(imola.quality_status, "gameplay_locked_9m_uniform_corridor")

    def test_imola_loads_with_locked_gameplay_corridor(self):
        loaded = load_track_geometry_v394("Imola")
        self.assertEqual(loaded.quality_status, "gameplay_locked_9m_uniform_corridor")
        # V396's pinned Imola candidate has 83 unique centreline stations.
        self.assertEqual(len(loaded.geometry.points), 83)
        self.assertEqual(loaded.width_right_m_by_point, (4.5,) * 83)
        self.assertEqual(loaded.width_left_m_by_point, (4.5,) * 83)
        self.assertIn("Not a surveyed local width profile", loaded.quality_note)
        self.assertIn("telemetry alignment remains rejected", loaded.quality_note)

    def test_pilot_accepted_real_centreline_runs_through_duel_audit(self):
        loaded = load_track_geometry_v394("Monza")
        ids = tuple(f"C{i:02d}" for i in range(18))
        samples = {}
        for i, cid in enumerate(ids):
            if cid == "C00":
                stations = (1000.0, 1005.0, 1010.0)
                offset = -0.5
            elif cid == "C01":
                stations = (1003.0, 1008.0, 1013.0)
                offset = 0.5
            else:
                base = 2000.0 + i * 50.0
                stations = (base, base + 5.0, base + 10.0)
                offset = 0.0
            samples[cid] = tuple(
                LateralMotionSampleV377(t, s, 180.0, offset)
                for t, s in zip((0.0, 0.5, 1.0), stations)
            )
        run = LateralMotionRunV377(loaded.geometry.circuit_length_m, samples)
        lengths = {cid: 4.5 for cid in ids}
        widths = {cid: 2.0 for cid in ids}
        audit = audit_track_frame_duel_v393(
            run, loaded.geometry, attacker_id="C00", defender_id="C01",
            vehicle_length_m_by_car=lengths, vehicle_width_m_by_car=widths,
        )
        self.assertEqual(audit.checked_timestamps, 3)
        self.assertEqual(audit.attacker_id, "C00")
        self.assertEqual(audit.defender_id, "C01")


    def test_real_track_widths_flag_a_car_beyond_track_edge(self):
        from V393.track_frame_duel_geometry_v393 import audit_track_frame_duel_v393
        loaded = load_track_geometry_v394("Monza")
        ids = tuple(f"C{i:02d}" for i in range(18))
        samples = {}
        for i, cid in enumerate(ids):
            if cid == "C00":
                stations = (1000.0, 1005.0, 1010.0)
                offset = 20.0
            elif cid == "C01":
                stations = (1003.0, 1008.0, 1013.0)
                offset = 0.0
            else:
                base = 2000.0 + i * 50.0
                stations = (base, base + 5.0, base + 10.0)
                offset = 0.0
            samples[cid] = tuple(
                LateralMotionSampleV377(t, s, 180.0, offset)
                for t, s in zip((0.0, 0.5, 1.0), stations)
            )
        run = LateralMotionRunV377(loaded.geometry.circuit_length_m, samples)
        audit = audit_track_frame_duel_v393(
            run, loaded.geometry, attacker_id="C00", defender_id="C01",
            vehicle_length_m_by_car={cid: 4.5 for cid in ids},
            vehicle_width_m_by_car={cid: 2.0 for cid in ids},
        )
        self.assertFalse(audit.frames[1].attacker_within_track)
        self.assertLess(audit.frames[1].attacker_track_edge_margin_m, 0.0)
        self.assertTrue(audit.frames[1].defender_within_track)

    def test_inventory_exposes_every_circuit_and_quality(self):
        rows = list_track_geometry_quality_v394()
        self.assertEqual(len(rows), 18)
        statuses = {row["circuit_name"]: row["quality_status"] for row in rows}
        self.assertEqual(statuses["États-Unis"], "accepted_for_pilot")
        self.assertEqual(statuses["Monza"], "accepted_for_pilot")
        self.assertEqual(statuses["Hockenheim"], "candidate_duel_geometry_passed_pending_runtime_validation")
        self.assertEqual(statuses["Abu Dhabi"], "rejected_geometry_mismatch")
        self.assertEqual(statuses["Imola"], "gameplay_locked_9m_uniform_corridor")


if __name__ == "__main__":
    unittest.main()
