"""V117: evidence-bound qualifying lap assembly and weekend integration.
V117 composes lap times from an explicit reference lap and externally calibrated
component deltas. It does not invent pace coefficients, setup optima, session
formats, or sporting tie-breaks. Every delta carries provenance.
"""
from __future__ import annotations
from math import isfinite
from typing import Any, Iterable, Mapping
from f1_official_driver_roster_v53 import load_official_roster_v53
from f1_practice_weekend_v116 import build_practice_handoff_v116, run_grand_prix_weekend_v116

_COMPONENTS = frozenset({"car", "setup", "driver", "circuit", "conditions", "tyre", "fuel", "other"})

def _finite_number(value: Any, label: str, *, positive: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be numeric")
    number = float(value)
    if not isfinite(number) or (positive and number <= 0):
        raise ValueError(f"{label} must be finite" + (" and positive" if positive else ""))
    return number

def _validate_setup_against_practice(setup_values: Mapping[str, Any], handoff: Mapping[str, Any]) -> dict[str, float]:
    if not isinstance(setup_values, Mapping):
        raise ValueError("setup_values must be a mapping")
    ranges = handoff["engineer_ranges_after_practice"]
    clean: dict[str, float] = {}
    for parameter, raw in setup_values.items():
        if parameter not in ranges:
            raise ValueError(f"No engineer range was established for setup parameter {parameter}")
        value = _finite_number(raw, f"setup value {parameter}")
        low, high = ranges[parameter]
        if not low <= value <= high:
            raise ValueError(f"Setup value {parameter}={value} is outside practice range [{low}, {high}]")
        clean[parameter] = value
    missing = set(ranges) - set(clean)
    if missing:
        raise ValueError(f"Missing chosen values for practice-tested setup parameters: {sorted(missing)}")
    return clean

def build_qualifying_pace_v117(pace_inputs: Iterable[Mapping[str, Any]], roster_csv: str,
                                practice_handoff: Mapping[str, Any]) -> dict:
    """Compose 18 qualifying times from sourced pace ledgers."""
    profiles = load_official_roster_v53(roster_csv)
    expected = {f"CAR-{i:02d}": (p.driver, p.team) for i, p in enumerate(profiles, 1)}
    rows = list(pace_inputs)
    if len(rows) != 18:
        raise ValueError("Exactly 18 qualifying pace ledgers are required")
    seen: set[str] = set()
    records: list[dict] = []
    audit: list[dict] = []
    for row in rows:
        if not isinstance(row, Mapping):
            raise ValueError("Each qualifying pace ledger must be a mapping")
        car_id = row.get("car_id")
        if car_id not in expected or car_id in seen:
            raise ValueError("Unknown or duplicate car_id in qualifying pace ledgers")
        seen.add(car_id)
        driver, team = expected[car_id]
        if (row.get("driver"), row.get("team")) != (driver, team):
            raise ValueError(f"Official driver/team mismatch for {car_id}")
        reference = _finite_number(row.get("reference_lap_s"), f"{car_id} reference_lap_s", positive=True)
        setup = _validate_setup_against_practice(row.get("setup_values", {}), practice_handoff)
        deltas = row.get("component_deltas")
        if not isinstance(deltas, list) or not deltas:
            raise ValueError(f"{car_id} must provide at least one sourced component delta")
        components = []
        component_names: set[str] = set()
        for item in deltas:
            if not isinstance(item, Mapping):
                raise ValueError("Every component delta must be a mapping")
            name = item.get("component")
            if name not in _COMPONENTS:
                raise ValueError(f"Unknown pace component: {name}")
            if name in component_names:
                raise ValueError(f"Duplicate pace component {name} for {car_id}")
            component_names.add(name)
            delta = _finite_number(item.get("delta_s"), f"{car_id} {name} delta_s")
            source, note = item.get("source"), item.get("note")
            if not isinstance(source, str) or not source.strip():
                raise ValueError(f"{car_id} {name} delta requires a source identifier")
            if not isinstance(note, str) or not note.strip():
                raise ValueError(f"{car_id} {name} delta requires an audit note")
            components.append({"component": name, "delta_s": delta, "source": source.strip(), "note": note.strip()})
        total_delta = sum(x["delta_s"] for x in components)
        lap = reference + total_delta
        if not isfinite(lap) or lap <= 0:
            raise ValueError(f"Calculated qualifying lap for {car_id} is not positive and finite")
        records.append({"car_id": car_id, "driver": driver, "team": team, "best_lap_s": round(lap, 6)})
        audit.append({"car_id": car_id, "reference_lap_s": reference, "setup_values": setup,
                      "component_deltas": components, "total_delta_s": round(total_delta, 6),
                      "calculated_lap_s": round(lap, 6)})
    if seen != set(expected):
        raise ValueError("Qualifying pace ledgers must cover the official 18-car roster")
    return {"version": "V117", "qualifying_records": records, "audit_ledger": audit,
            "contract": {"official_roster_verified": True, "setup_values_checked_against_v116_ranges": True,
                         "all_pace_deltas_have_provenance": True, "pace_coefficients_invented": False,
                         "reference_laps_invented": False, "qualifying_session_format_added": False,
                         "sporting_rules_changed": False}}

def run_grand_prix_weekend_v117(roster_csv: str, practice_sessions: Iterable[Mapping[str, Any]],
                                co_driver_feedback: Iterable[Mapping[str, Any]],
                                qualifying_pace_inputs: Iterable[Mapping[str, Any]], **weekend_options: Any) -> dict:
    """Run V116 practice -> V117 pace assembly -> V115 grid/race/championship."""
    handoff = build_practice_handoff_v116(practice_sessions, co_driver_feedback)
    pace = build_qualifying_pace_v117(qualifying_pace_inputs, roster_csv, handoff)
    weekend = run_grand_prix_weekend_v116(roster_csv, practice_sessions, co_driver_feedback,
                                          pace["qualifying_records"], **weekend_options)
    weekend["version"] = "V117"
    weekend["qualifying_pace"] = pace
    weekend["weekend_contract"].update({
        "v117_pace_assembly_connected": True,
        "practice_setup_ranges_enforced": pace["contract"]["setup_values_checked_against_v116_ranges"],
        "qualifying_pace_provenance_complete": pace["contract"]["all_pace_deltas_have_provenance"],
    })
    return weekend

__all__ = ["build_qualifying_pace_v117", "run_grand_prix_weekend_v117"]
