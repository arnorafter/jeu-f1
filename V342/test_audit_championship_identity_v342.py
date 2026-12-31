"""Regression tests for the additive V342 championship identity audit."""
from __future__ import annotations

import unittest

from V341.audit_full_season_artifact_v341 import SeasonArtifactAuditErrorV341
from V341.test_audit_full_season_artifact_v341 import _valid_payload
from V342.audit_championship_identity_v342 import audit_championship_identity_v342


class TestChampionshipIdentityAuditV342(unittest.TestCase):
    def test_accepts_exact_unique_championship_rosters(self):
        report = audit_championship_identity_v342(_valid_payload())
        self.assertEqual(report["championship_identity_check"], "passed")

    def test_rejects_duplicate_driver_and_missing_driver(self):
        payload = _valid_payload()
        payload["driver_championship"][-1]["driver"] = payload["driver_championship"][0]["driver"]
        with self.assertRaisesRegex(SeasonArtifactAuditErrorV341, "Driver championship identities must be unique"):
            audit_championship_identity_v342(payload)

    def test_rejects_duplicate_team_and_missing_team(self):
        payload = _valid_payload()
        payload["team_championship"][-1]["team"] = payload["team_championship"][0]["team"]
        with self.assertRaisesRegex(SeasonArtifactAuditErrorV341, "Team championship identities must be unique"):
            audit_championship_identity_v342(payload)


if __name__ == "__main__":
    unittest.main()
