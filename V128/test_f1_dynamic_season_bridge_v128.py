import copy
import unittest

from fixtures_v117 import synthetic_complete_input
from V127.f1_incident_physical_context_v127 import (
    IncidentObservationV127,
    SafetyCarDecisionV127,
)
from V128.f1_dynamic_season_bridge_v128 import (
    bind_dynamic_policies_v128,
    prepare_dynamic_season_inputs_v128,
    run_dynamic_season_v128,
)


def dynamic_payload():
    payload = copy.deepcopy(synthetic_complete_input())
    for item in payload["rounds"]:
        item["safety_car"] = None
    return payload


class V128DynamicSeasonBridgeTests(unittest.TestCase):
    def test_prepares_all_18_gp_plans_without_fixed_safety_car(self):
        prepared = prepare_dynamic_season_inputs_v128(dynamic_payload())
        self.assertEqual(prepared.driver_count, 18)
        self.assertEqual(len(prepared.rounds), 18)
        self.assertEqual(prepared.grand_prix_order[0], "Abu Dhabi")
        self.assertEqual(prepared.grand_prix_order[-1], "Chine")
        self.assertTrue(all(not item.config.safety_car_laps for item in prepared.rounds))
        self.assertIn("Static Safety Car schedules are rejected", prepared.note)

    def test_rejects_preprogrammed_safety_car_from_legacy_v117_input(self):
        payload = copy.deepcopy(synthetic_complete_input())
        self.assertIsNotNone(payload["rounds"][0]["safety_car"])
        with self.assertRaisesRegex(ValueError, "pre-programmed Safety Car schedules are forbidden"):
            prepare_dynamic_season_inputs_v128(payload)

    def test_requires_explicit_incident_and_policy_factories(self):
        prepared = prepare_dynamic_season_inputs_v128(dynamic_payload())
        with self.assertRaisesRegex(TypeError, "explicit incident_source_factory"):
            bind_dynamic_policies_v128(
                prepared,
                incident_source_factory=None,
                safety_car_policy_factory=lambda gp: lambda context: SafetyCarDecisionV127(
                    False, "QA only"
                ),
            )

    def test_runs_18_rounds_through_v127_with_caller_owned_qa_policy(self):
        prepared = prepare_dynamic_season_inputs_v128(dynamic_payload())
        observed = []

        def source_factory(gp):
            def source(context):
                observed.append((gp, context.lap))
                if context.lap == 2 and gp == "Abu Dhabi":
                    return (
                        IncidentObservationV127(
                            incident_id="qa-only-abu-dhabi-lap-2",
                            lap=2,
                            incident_type="qa-observation",
                            involved_car_ids=("CAR-01",),
                        ),
                    )
                return ()
            return source

        def policy_factory(gp):
            def policy(context):
                active = gp == "Abu Dhabi" and context.race_state.lap == 2
                incident_ids = tuple(row.incident_id for row in context.incidents.incidents)
                return SafetyCarDecisionV127(
                    active=active,
                    reason="V128 deterministic QA fixture only",
                    incident_ids=incident_ids,
                )
            return policy

        result = run_dynamic_season_v128(
            prepared,
            incident_source_factory=source_factory,
            safety_car_policy_factory=policy_factory,
        )
        self.assertEqual(len(result.classified_races), 18)
        self.assertEqual(result.championship.completed_grands_prix, 18)
        self.assertEqual(len(result.championship.drivers), 18)
        self.assertEqual(len(result.championship.teams), 6)
        self.assertEqual(
            sum(row.points for row in result.championship.drivers),
            sum(row.points for row in result.championship.teams),
        )
        self.assertEqual(len(result.incident_results), 18)
        first = result.incident_results[0]
        self.assertEqual(
            [row.lap for row in first.decisions if row.active],
            [2],
        )
        self.assertEqual(
            [row.lap for row in result.incident_results[1].decisions if row.active],
            [],
        )
        self.assertEqual(len(observed), 18 * 5)

    def test_factory_return_values_must_be_callables(self):
        prepared = prepare_dynamic_season_inputs_v128(dynamic_payload())
        with self.assertRaisesRegex(TypeError, "incident source factory must return a callable"):
            bind_dynamic_policies_v128(
                prepared,
                incident_source_factory=lambda gp: (),
                safety_car_policy_factory=lambda gp: lambda context: SafetyCarDecisionV127(
                    False, "QA only"
                ),
            )


if __name__ == "__main__":
    unittest.main()
