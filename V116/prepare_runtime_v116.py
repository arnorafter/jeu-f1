"""Extract the pinned historical runtime modules needed by the hosted F1 engine."""
from __future__ import annotations

from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "F1_Race_Physics_V57_research_package.zip"
RUNTIME = ROOT / "runtime"
REQUIRED = {
    "f1_driver_ai_v51.py",
    "f1_race_field_v50.py",
    "f1_race_physics_v40.py",
    "f1_engine_reliability_v41.py",
    "f1_integrated_physics_v41.py",
    "f1_official_driver_roster_v53.py",
    "V53_official_driver_roster.csv",
}


def main() -> None:
    if not ARCHIVE.is_file():
        raise SystemExit("Committed historical engine archive is missing")
    RUNTIME.mkdir(parents=True, exist_ok=True)
    with ZipFile(ARCHIVE) as source:
        damaged = source.testzip()
        if damaged:
            raise SystemExit(f"Historical engine archive is corrupt: {damaged}")
        members = {}
        for name in source.namelist():
            basename = Path(name).name
            if basename in REQUIRED:
                if basename in members:
                    raise SystemExit(f"Duplicate historical runtime member: {basename}")
                members[basename] = name
        missing = sorted(REQUIRED - members.keys())
        if missing:
            raise SystemExit(f"Historical engine archive is missing: {missing}")
        for basename, member in members.items():
            (RUNTIME / basename).write_bytes(source.read(member))
    print(f"V116 runtime restored: {len(REQUIRED)} pinned historical files", flush=True)


if __name__ == "__main__":
    main()
