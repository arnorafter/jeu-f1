"""Build the approved 216 engine targets from V248/V249/V250 snapshots."""
from __future__ import annotations
from typing import Any
PARAMETERS = ("engine_race_mode", "engine_qualifying_mode")
def build_engine_session_targets_v251(snapshots: dict[str, dict[str, Any]]) -> dict[str, Any]:
    expected = {"DRY":"V248", "WET":"V249", "SOAKED":"V250"}
    if set(snapshots) != set(expected):
        raise ValueError("V251 requires DRY, WET and SOAKED snapshots")
    records=[]
    for weather, version in expected.items():
        snapshot=snapshots[weather]
        if snapshot.get("version") != version:
            raise ValueError(f"{weather} must use {version}")
        for circuit in snapshot["circuits"]:
            values={row["parameter"]:row["optimal_value"] for row in circuit["targets"]}
            for parameter, retained_session in (("engine_race_mode","RACE"),("engine_qualifying_mode","QUALIFYING")):
                base=values[parameter]
                if not 7 <= base <= 100:
                    raise ValueError("Engine source optimum must allow the approved seven-point session offset")
                for session, value in ((retained_session,base),("QUALIFYING" if retained_session=="RACE" else "RACE",base-7)):
                    records.append({
                        "gp":circuit["gp"],"season":2027,"weather":weather,
                        "session":session,"parameter":parameter,"optimal_value":value,
                        "status":"APPROVED","source_version":version,
                        "source":"V251_APPROVED_MINUS_7_SESSION_RULE",
                    })
    if len(records)!=216:
        raise ValueError("V251 must produce exactly 216 engine targets")
    return {
        "version":"V251_ENGINE_SESSION_CALIBRATION","season":2027,
        "unit":"setup_points_0_100",
        "calibration_rule":"engine_race_mode retains the dry/wet/soaked source target in RACE and is 7 points lower in QUALIFYING; engine_qualifying_mode retains its source target in QUALIFYING and is 7 points lower in RACE.",
        "source_snapshots":expected,"records":records,
    }
