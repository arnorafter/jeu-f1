"""V307 — source-provenance crosswalk for the seven missing V174 circuit exposures."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from V305.v2_matrix_readiness_audit_v305 import audit_v2_matrix_readiness_v305

VERSION = "V307"
EVIDENCE_PATH = Path(__file__).with_name("v178_missing_telemetry_evidence_v307.json")

def audit_missing_telemetry_provenance_v307(evidence: dict[str, Any] | None = None) -> dict[str, Any]:
    if evidence is None:
        evidence = json.loads(EVIDENCE_PATH.read_text(encoding="utf-8"))
    upstream_path = Path(__file__).resolve().parents[1] / "V178" / "seven_circuit_event_validation_v178.json"
    upstream = json.loads(upstream_path.read_text(encoding="utf-8"))
    exclusions = upstream.get("exclusions")
    if not isinstance(exclusions, list):
        raise ValueError("V307 requires the V178 exclusion ledger")
    if evidence.get("upstream_sha") != "b6dbc3ecef39e4413497e9008e19267c5a6899c5":
        raise ValueError("V307 evidence does not pin the expected V178 source")
    if evidence.get("missing_game_gps") is None:
        raise ValueError("V307 missing-GP evidence is absent")
    source_groups = {row.get("circuit"): row for row in exclusions}
    missing = evidence["missing_game_gps"]
    if len(missing) != 7:
        raise ValueError("V307 must document exactly seven missing game GPs")
    for gp, item in missing.items():
        group = source_groups.get(item.get("source_group"))
        if group is None:
            raise ValueError(f"V307 {gp}: V178 source exclusion group not found")
        if group.get("status") != item.get("status") or group.get("reason") != item.get("reason"):
            raise ValueError(f"V307 {gp}: source status/reason differs from V178")
    telemetry = audit_v2_matrix_readiness_v305()
    if set(missing) != set(telemetry["missing_game_gps"]):
        raise ValueError("V307 provenance does not cover exactly the V305 missing circuits")
    if len(evidence.get("validated_v178_circuits", [])) != 7 or evidence.get("validated_v178_laps") != 42:
        raise ValueError("V307 V178 validation scope mismatch")
    if evidence.get("imputation_applied") or evidence.get("seconds_calculated") or evidence.get("game_driver_scores_used"):
        raise ValueError("V307 evidence must remain telemetry-only with no imputation/calibration")
    return {
        "version": VERSION,
        "v174_exposure_circuits": telemetry["circuits_with_v174_exposure"],
        "v174_missing_circuits": telemetry["circuits_missing_exposure"],
        "missing_circuit_provenance_complete": True,
        "missing_by_status": {
            status: sorted(gp for gp, item in missing.items() if item["status"] == status)
            for status in sorted({item["status"] for item in missing.values()})
        },
        "v178_validated_circuits": list(evidence["validated_v178_circuits"]),
        "v178_validated_laps": evidence["validated_v178_laps"],
        "v178_adds_new_v174_circuit_coverage": False,
        "geometry_can_replace_telemetry": False,
        "missing_exposure_imputed": False,
        "chrono_seconds_calculated": False,
        "production_coefficients_changed": False,
    }

__all__ = ["VERSION", "audit_missing_telemetry_provenance_v307"]
