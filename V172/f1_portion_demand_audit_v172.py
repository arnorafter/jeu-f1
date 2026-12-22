"""V172: audit of qualitative portion categories for the 18 game circuits."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any

MANIFEST_PATH = Path(__file__).with_name("portion_inventory_v172.json")
EXPECTED_TOTALS = {
    "braking": 52, "straight": 51, "sequence": 24, "fast_corner": 16,
    "slow_corner": 5, "relaunch": 16, "special_geometry": 8,
}

def load_portion_inventory_v172(path: Path = MANIFEST_PATH) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))

def audit_portion_inventory_v172(data: dict[str, Any]) -> dict[str, Any]:
    circuits = data["circuits"]
    categories = data["categories"]
    if len(circuits) != 18 or len({c["name"] for c in circuits}) != 18:
        raise ValueError("Expected 18 unique championship circuits")
    if any("Monaco" in c["name"] for c in circuits):
        raise ValueError("Optional Monaco must not enter the validated 18-GP calendar")
    totals = {cat: sum(c["dominant_category_counts"][cat] for c in circuits) for cat in categories}
    row_counts = {c["name"]: sum(c["dominant_category_counts"][cat] for cat in categories) for c in circuits}
    if any(row_counts[c["name"]] != c["portion_count"] for c in circuits):
        raise ValueError("A circuit portion count does not match its dominant-category counts")
    if sum(row_counts.values()) != 172:
        raise ValueError("Expected 172 classified portions across the 18 circuits")
    if totals != EXPECTED_TOTALS or totals != data["totals"]["category_counts"]:
        raise ValueError(f"Unexpected category totals: {totals}")
    if data["totals"]["circuits"] != 18 or data["totals"]["portion_records"] != 172:
        raise ValueError("Manifest totals are inconsistent")
    if not any("not distance weights" in x for x in data["limitations"]):
        raise ValueError("Count-only limitation must remain explicit")
    return {"circuits":18,"portions":172,"category_counts":totals,"distance_weighted":False,"pilot_seconds_calculated":False}

__all__ = ["load_portion_inventory_v172", "audit_portion_inventory_v172"]
