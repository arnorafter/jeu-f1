"""V281 — systematic audit of the twelve official driver characteristics."""
from __future__ import annotations
import copy
import inspect
import json
import random
import re
from dataclasses import is_dataclass
from pathlib import Path
from zipfile import ZipFile

from V114.f1_new_game_setup_v114 import DRIVER_ATTRIBUTES
from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116

ATTRIBUTE_LABELS = {
    "setup": "Réglages",
    "overtaking": "Dépassement",
    "defense": "Défense",
    "qualifying": "Qualifications",
    "risk": "Prise de risque",
    "tyre_management": "Gestion des pneus",
    "fast_corner": "Virages rapides",
    "slow_corner": "Virages lents",
    "tactics": "Tactique",
    "pressure": "Résistance à la pression",
    "dry": "Pilotage sur le sec",
    "wet": "Pilotage sous la pluie",
}

def _scenarios(count: int = 160):
    from f1_driver_ai_v51 import RaceSituationV51
    rng = random.Random(281)
    compounds = ("Soft", "Medium", "Hard", "Intermediate", "Wet")
    result = []
    for i in range(count):
        lap = rng.randint(1, 57)
        result.append(RaceSituationV51(
            lap=lap, race_laps=58, position=rng.randint(1, 18),
            gap_ahead_s=rng.choice((0.15, 0.35, 0.7, 1.5, 3.0, 7.0)),
            gap_behind_s=rng.choice((0.15, 0.35, 0.7, 1.5, 3.0, 7.0)),
            rubber_remaining_percent=float(rng.choice((8, 18, 30, 45, 60, 75, 90))),
            tyre_temperature_c=float(rng.choice((65, 75, 85, 95, 105, 115))),
            tyre_cliff_active=rng.choice((False, False, True)),
            engineer_window_remaining_percent=float(rng.choice((0, 5, 15, 30, 50, 75, 100))),
            rain_intensity=float(rng.choice((0.0, 0.0, 0.15, 0.35, 0.6, 0.9, 1.0))),
            recommended_compound=rng.choice(compounds),
            current_compound=rng.choice(compounds),
            fuel_margin_laps=float(rng.choice((0.3, 0.8, 1.5, 3.0, 6.0, 12.0, 25.0))),
            safety_car=rng.choice((False, False, False, True)),
        ))
    return result

def _source_usage():
    attrs = tuple(DRIVER_ATTRIBUTES)
    hits = {key: [] for key in attrs}
    roots = [Path(".")]
    for root in roots:
        for path in root.rglob("*.py"):
            if any(part.startswith(".") for part in path.parts) or "site-packages" in str(path):
                continue
            try:
                content = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            for key in attrs:
                if re.search(r"\b(?:profile|driver|pilot)\s*\.\s*" + re.escape(key) + r"\b", content):
                    hits[key].append(str(path))
    archive = Path("F1_Race_Physics_V57_research_package.zip")
    archive_hits = {key: [] for key in attrs}
    if archive.is_file():
        with ZipFile(archive) as source:
            for name in source.namelist():
                if not name.endswith(".py"):
                    continue
                try:
                    content = source.read(name).decode("utf-8")
                except (UnicodeDecodeError, KeyError):
                    continue
                for key in attrs:
                    if re.search(r"\b(?:profile|driver|pilot)\s*\.\s*" + re.escape(key) + r"\b", content):
                        archive_hits[key].append(name)
    return {
        key: {"tracked_files": sorted(set(hits[key])), "runtime_archive_files": sorted(set(archive_hits[key]))}
        for key in attrs
    }

def _archive_field_ai_context():
    archive = Path("F1_Race_Physics_V57_research_package.zip")
    if not archive.is_file():
        return {"available": False, "source": "", "consumers": []}
    target = "F1_V52_work/f1_race_field_ai_v52.py"
    source_text = ""
    consumers = []
    with ZipFile(archive) as source:
        for name in source.namelist():
            if not name.endswith(".py"):
                continue
            try:
                content = source.read(name).decode("utf-8")
            except (UnicodeDecodeError, KeyError):
                continue
            if name == target:
                source_text = content
            elif "f1_race_field_ai_v52" in content:
                consumers.append(name)
    return {"available": bool(source_text), "source": source_text, "consumers": sorted(consumers)}

def build_driver_characteristics_audit_v281() -> dict:
    from f1_driver_ai_v51 import decide_driver_action_v51
    profiles = load_driver_profiles_v116()
    if len(profiles) != 18:
        raise ValueError("V281 requires all 18 official driver profiles")
    if not is_dataclass(profiles[0]):
        raise TypeError("V281 expected official driver profiles to be dataclasses")
    scenarios = _scenarios()
    outcomes = {}
    profile_class = type(profiles[0])
    original_validate = profile_class.validate
    profile_class.validate = lambda self: None
    try:
        for attr in DRIVER_ATTRIBUTES:
            changed = 0
            mode_changes = 0
            pit_changes = 0
            explanation_changes = 0
            for profile in profiles:
                low = copy.copy(profile)
                high = copy.copy(profile)
                object.__setattr__(low, attr, 60)
                object.__setattr__(high, attr, 97)
                for situation in scenarios:
                    a = decide_driver_action_v51(low, situation)
                    b = decide_driver_action_v51(high, situation)
                    if (a.driving_mode, a.pit_recommendation) != (b.driving_mode, b.pit_recommendation):
                        changed += 1
                    if a.driving_mode != b.driving_mode:
                        mode_changes += 1
                    if a.pit_recommendation != b.pit_recommendation:
                        pit_changes += 1
                    if tuple(a.explanation) != tuple(b.explanation):
                        explanation_changes += 1
            outcomes[attr] = {
                "label": ATTRIBUTE_LABELS.get(attr, attr),
                "tested_profiles": len(profiles),
                "tested_situations_per_profile": len(scenarios),
                "decision_changes": changed,
                "driving_mode_changes": mode_changes,
                "pit_recommendation_changes": pit_changes,
                "explanation_changes": explanation_changes,
                "decision_model_effect_detected": changed > 0,
            }
    finally:
        profile_class.validate = original_validate
    return {
        "version": "V281",
        "driver_count": len(profiles),
        "attribute_count": len(DRIVER_ATTRIBUTES),
        "attributes": outcomes,
        "source_usage": _source_usage(),
        "archived_v52_field_ai": _archive_field_ai_context(),
        "decision_function_source": inspect.getsource(decide_driver_action_v51),
        "scope": "sensitivity audit only; no gameplay coefficients or production behavior changed",
    }

__all__ = ["build_driver_characteristics_audit_v281"]
