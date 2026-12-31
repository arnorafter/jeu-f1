import unittest

from incident_policy_readiness_v354 import (
    RequirementStatus,
    incident_safety_car_readiness_v354,
)


class V354IncidentSafetyCarReadinessTests(unittest.TestCase):
    def test_production_is_blocked_while_approved_scope_lacks_parameters(self):
        report = incident_safety_car_readiness_v354()
        self.assertFalse(report.ready_for_production)
        self.assertIn("INC-01", report.blockers)
        self.assertIn("SC-01", report.blockers)

    def test_no_vsc_is_explicitly_excluded_not_a_blocker(self):
        report = incident_safety_car_readiness_v354()
        vsc = next(x for x in report.requirements if x.requirement_id == "SC-06")
        self.assertEqual(vsc.status, RequirementStatus.EXPLICITLY_EXCLUDED)
        self.assertNotIn("SC-06", report.blockers)

    def test_existing_technical_context_is_not_misrepresented_as_policy(self):
        report = incident_safety_car_readiness_v354()
        context = next(x for x in report.requirements if x.requirement_id == "TECH-01")
        self.assertEqual(context.status, RequirementStatus.TECHNICAL_BRIDGE_EXISTS)
        self.assertNotIn("TECH-01", report.blockers)

    def test_all_unresolved_production_inputs_are_visible(self):
        report = incident_safety_car_readiness_v354()
        expected = {"INC-03", "INC-04", "SC-02", "SC-04", "SC-05"}
        self.assertTrue(expected.issubset(set(report.blockers)))

    def test_historical_counts_are_evidence_only(self):
        report = incident_safety_car_readiness_v354()
        evidence = next(x for x in report.requirements if x.requirement_id == "DATA-01")
        self.assertEqual(evidence.status, RequirementStatus.TECHNICAL_BRIDGE_EXISTS)
        self.assertNotIn("DATA-01", report.blockers)


if __name__ == "__main__":
    unittest.main(verbosity=2)
