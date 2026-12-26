"""V245 — player-safe readiness status for setup optimum integration.

This module reports whether the approved shared snapshots and separate engine
session calibration are available. It never returns any optimum values.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from V244.setup_optima_snapshot_adapter_v244 import (
    ENGINE_CALIBRATION_VERSION,
    build_shared_target_records_v244,
    load_seed_snapshots_v244,
    validate_engine_calibration_v244,
)

VERSION = "V245"
SEED_SEASON = 2027
ENGINE_TARGET_COUNT = 18 * 3 * 2 * 2


def build_setup_optima_readiness_report_v245(
    *,
    root: str | Path | None = None,
    calibration_path: str | Path | None = None,
) -> dict[str, Any]:
    """Report counts and blockers without disclosing any hidden setup targets."""
    repository_root = Path(root) if root is not None else Path(__file__).resolve().parents[1]
    snapshots = load_seed_snapshots_v244(repository_root)
    shared_records = build_shared_target_records_v244(snapshots, season=SEED_SEASON)
    source_path = (
        Path(calibration_path) if calibration_path is not None
        else repository_root / "V244" / "engine_session_targets_2027.json"
    )

    calibration_status = "MISSING"
    approved_engine_count = 0
    reason = "ENGINE_SESSION_CALIBRATION_MISSING"
    if source_path.is_file():
        try:
            payload = json.loads(source_path.read_text(encoding="utf-8"))
            if not isinstance(payload, dict):
                raise ValueError("Calibration file must contain an object")
            if payload.get("version") != ENGINE_CALIBRATION_VERSION:
                raise ValueError("Unexpected engine calibration version")
            if payload.get("season") != SEED_SEASON:
                raise ValueError("Engine calibration season must be 2027")
            records = validate_engine_calibration_v244(
                payload.get("records", []), season=SEED_SEASON
            )
            approved_engine_count = len(records)
            calibration_status = "APPROVED"
            reason = None
        except (OSError, UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError):
            calibration_status = "INVALID"
            reason = "ENGINE_SESSION_CALIBRATION_INVALID"

    ready = calibration_status == "APPROVED"
    return {
        "version": VERSION,
        "season": SEED_SEASON,
        "official_gp_count": 18,
        "weather_count": 3,
        "shared_targets_required": 324,
        "shared_targets_loaded": len(shared_records),
        "engine_targets_required": ENGINE_TARGET_COUNT,
        "engine_targets_approved": approved_engine_count,
        "engine_calibration_status": calibration_status,
        "ready_for_penalty_calculation": ready,
        "hidden_optima_exposed": False,
        "reason": reason,
        "message": (
            "Le calcul des réglages est prêt."
            if ready else
            "Les réglages communs sont chargés. Le calcul du temps perdu ou gagné "
            "attend encore la validation des modes moteur pour la qualification et la course."
        ),
    }


__all__ = ["VERSION", "build_setup_optima_readiness_report_v245"]
