import unittest
from dataclasses import replace

from incident_policy_readiness_v354 import (
    RequirementStatus,
    incident_safety_car_readiness_v354,
)
from incident_readiness_integrity_v371 import audit_incident_readiness_v371


class V371IncidentReadinessIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.report = incident_safety_car_readiness_v354()

    def test_current_v354_report_passes_without_changing_readiness(self):
        result = audit_incident_readiness_v371(self.report)
        self.assertEqual(result["audit_status"], "PASS")
        self.assertFalse(result["production_ready"])
        self.assertEqual(result["blocker_count"], len(self.report.blockers))
        self.assertFalse(result["policy_values_added"])

    def test_duplicate_requirement_ids_are_rejected(self):
        duplicated = replace(
            self.report,
            requirements=self.report.requirements + (self.report.requirements[0],),
        )
        with self.assertRaisesRegex(ValueError, "unique"):
            audit_incident_readiness_v371(duplicated)

    def test_stale_blocker_list_is_rejected(self):
        stale = replace(self.report, blockers=())
        with self.assertRaisesRegex(ValueError, "blocker list"):
            audit_incident_readiness_v371(stale)

    def test_contradictory_ready_flag_is_rejected(self):
        contradictory = replace(self.report, ready_for_production=True)
        with self.assertRaisesRegex(ValueError, "readiness flag"):
            audit_incident_readiness_v371(contradictory)

    def test_technical_bridge_cannot_be_a_production_blocker(self):
        item = next(x for x in self.report.requirements if x.status == RequirementStatus.TECHNICAL_BRIDGE_EXISTS)
        changed = replace(item, production_blocker=True)
        requirements = tuple(changed if x.requirement_id == item.requirement_id else x for x in self.report.requirements)
        inconsistent = replace(self.report, requirements=requirements)
        with self.assertRaisesRegex(ValueError, "cannot be a production blocker"):
            audit_incident_readiness_v371(inconsistent)

    def test_missing_evidence_is_rejected(self):
        item = self.report.requirements[0]
        changed = replace(item, evidence=" ")
        requirements = tuple(changed if x.requirement_id == item.requirement_id else x for x in self.report.requirements)
        inconsistent = replace(self.report, requirements=requirements)
        with self.assertRaisesRegex(ValueError, "missing evidence"):
            audit_incident_readiness_v371(inconsistent)

    def test_non_report_input_is_rejected(self):
        with self.assertRaises(TypeError):
            audit_incident_readiness_v371({})


if __name__ == "__main__":
    unittest.main(verbosity=2)
