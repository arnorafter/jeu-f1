"""V293 — regression guard: physical-evidence intake is not a game prerequisite.

The validated management-game path uses the frozen V120 ratings and V101/V117
simulation. V224/V229/V292 remain optional evidence tooling and must not become
runtime imports of the playable season/race launchers.
"""
from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAYABLE_RUNTIME_FILES = (
    "V117/f1_season_plan_builder_v117.py",
    "V119/f1_season_launcher_v119.py",
    "V261/live_race_session_v261.py",
    "V276/race_fuel_season_launcher_v276.py",
)
FORBIDDEN_EVIDENCE_MODULES = {
    "V224", "V228", "V229", "V292",
}


def audit_optional_physical_evidence_boundary_v293() -> dict:
    """Check that optional physical intake cannot gate playable launch paths."""
    imports = {}
    for relative in PLAYABLE_RUNTIME_FILES:
        path = ROOT / relative
        if not path.is_file():
            raise FileNotFoundError(f"V293 expected playable runtime file: {relative}")
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=relative)
        modules = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                modules.add(node.module.split(".")[0])
        forbidden = sorted(modules & FORBIDDEN_EVIDENCE_MODULES)
        if forbidden:
            raise ValueError(
                f"V293 optional physical-evidence modules imported by {relative}: {forbidden}"
            )
        imports[relative] = sorted(modules)

    required = {
        "V117/f1_season_plan_builder_v117.py": {"V116", "V123"},
        "V261/live_race_session_v261.py": set(),
        "V276/race_fuel_season_launcher_v276.py": {"V117", "V275"},
    }
    for path, expected in required.items():
        missing = expected - set(imports[path])
        if missing:
            raise ValueError(f"V293 expected approved runtime dependencies missing from {path}: {sorted(missing)}")

    return {
        "version": "V293",
        "playable_runtime_files": list(PLAYABLE_RUNTIME_FILES),
        "forbidden_evidence_modules": sorted(FORBIDDEN_EVIDENCE_MODULES),
        "physical_evidence_is_launch_prerequisite": False,
        "approved_static_vehicle_source": "V120",
        "race_runtime": "V101",
        "season_plan_runtime": "V117",
        "season_launcher_runtime": "V276",
        "imports": imports,
    }


__all__ = ["audit_optional_physical_evidence_boundary_v293"]
