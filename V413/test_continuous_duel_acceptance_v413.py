"""V413 — integration gate prevents sampled-only false acceptance."""
import unittest

from V394.track_geometry_loader_v394 import load_track_geometry_v394
from V401.test_hockenheim_duel_geometry_v401 import IDS, make_source
from V395.track_aware_overtake_v395 import run_track_aware_overtake_v395
from V413.continuous_duel_acceptance_v413 import audit_continuous_duel_acceptance_v413


class V413ContinuousAcceptanceTests(unittest.TestCase):
    def run_probe(self, station):
        loaded = load_track_geometry_v394("Nürburgring", allow_unvalidated=True)
        result = run_track_aware_overtake_v395(
            make_source(loaded.geometry.circuit_length_m, station),
            circuit_name="Nürburgring", scenario_id="inside_pass_clearance",
            attacker_id="C00", defender_id="C01",
            max_lateral_speed_mps_by_car={cid: 3.0 for cid in IDS},
            max_lateral_accel_mps2_by_car={cid: 5.0 for cid in IDS},
            vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
            vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
            envelope_radius_m=0.75, initial_attacker_deficit_m=8.0,
            maximum_side_by_side_gap_m=4.1, required_exit_lead_m=4.0,
            allow_unvalidated_geometry=True,
        )
        return audit_continuous_duel_acceptance_v413(
            result.geometry_audit,
            vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
            vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
            sampled_candidate_accepted=result.candidate_accepted,
            max_subdivisions=4096,
        )

    def test_midpoint_overlap_blocks_sampled_only_acceptance(self):
        outcome = self.run_probe(899.44)
        self.assertTrue(outcome.sampled_contact_free)
        self.assertTrue(outcome.midpoint_overlap_detected)
        self.assertFalse(outcome.swept_fully_certified_clear)
        self.assertFalse(outcome.accepted)

    def test_clear_car_to_car_probe_stays_blocked_without_wheel_geometry(self):
        outcome = self.run_probe(404.94)
        self.assertTrue(outcome.sampled_contact_free)
        self.assertTrue(outcome.swept_fully_certified_clear)
        self.assertFalse(outcome.midpoint_overlap_detected)
        self.assertFalse(outcome.accepted)


if __name__ == "__main__":
    unittest.main(verbosity=2)
