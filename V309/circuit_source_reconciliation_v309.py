"""V309 — reconciled 18-GP source inventory across V307 and V308.

This joins telemetry provenance (V307) to qualitative portion coverage (V308).
It does not turn categorical counts into physical exposure and does not
calculate lap-time gains. Missing telemetry remains missing.
"""
from __future__ import annotations

from V307.circuit_empirical_demand_v307 import CIRCUIT_DEMAND_V307
from V308.circuit_portion_exposure_v308 import PORTION_COUNTS_V308

V307_TO_V308 = {
    "Abu Dhabi": "Abu Dhabi – Yas Marina",
    "Mexico": "Mexico – Hermanos Rodríguez",
    "Canada": "Canada – Gilles-Villeneuve",
    "Brazil": "Brésil – Interlagos",
    "Australia": "Australie – Albert Park",
    "Silverstone": "Silverstone",
    "Monza": "Monza",
    "Imola": "Imola",
    "Espagne": "Barcelone-Catalunya",
    "Autriche": "Red Bull Ring",
    "Hockenheim": "Hockenheimring",
    "Nürburgring": "Nürburgring",
    "Zandvoort": "Zandvoort",
    "Japon": "Suzuka",
    "Belgique": "Spa",
    "Bahreïn": "Bahreïn – Sakhir",
    "États-Unis": "États-Unis – Austin / COTA",
    "Chine": "Chine – Shanghai",
}


def build_reconciled_inventory_v309() -> list[dict]:
    """Return one row per GP with telemetry and categorical-source provenance."""
    rows = []
    for demand in CIRCUIT_DEMAND_V307:
        gp = demand["gp"]
        portion_key = V307_TO_V308[gp]
        rows.append({
            "gp": gp,
            "portion_reference_name": portion_key,
            "telemetry_kind": demand["telemetry_kind"],
            "length_m": demand["length_m"],
            "valid_samples": demand.get("valid_samples"),
            "brake_active_time_pct": demand.get("brake_active_time_pct"),
            "brake_active_distance_pct": demand.get("brake_active_distance_pct"),
            "full_throttle_time_pct": demand.get("full_throttle_time_pct"),
            "full_throttle_distance_pct": demand.get("full_throttle_distance_pct"),
            "portion_category_counts": dict(PORTION_COUNTS_V308[portion_key]),
            "portion_count_total": sum(PORTION_COUNTS_V308[portion_key].values()),
        })
    return rows


RECONCILED_INVENTORY_V309 = build_reconciled_inventory_v309()


def validate_reconciled_inventory_v309() -> None:
    if len(RECONCILED_INVENTORY_V309) != 18:
        raise ValueError("V309 must reconcile exactly 18 championship GPs")
    if set(V307_TO_V308) != {row["gp"] for row in CIRCUIT_DEMAND_V307}:
        raise ValueError("V307/V308 mapping does not cover the exact V307 calendar")
    if set(V307_TO_V308.values()) != set(PORTION_COUNTS_V308):
        raise ValueError("V307/V308 mapping does not cover the exact V308 calendar")
    if len(set(V307_TO_V308.values())) != 18:
        raise ValueError("V307/V308 mapping must be one-to-one")
    for row in RECONCILED_INVENTORY_V309:
        if row["telemetry_kind"] == "geometry_only":
            telemetry_fields = (
                "valid_samples", "brake_active_time_pct",
                "brake_active_distance_pct", "full_throttle_time_pct",
                "full_throttle_distance_pct",
            )
            if any(row[field] is not None for field in telemetry_fields):
                raise ValueError(f"{row['gp']}: geometry-only GP contains telemetry")
        if row["telemetry_kind"] == "aggregate":
            if row["brake_active_distance_pct"] is not None:
                raise ValueError(f"{row['gp']}: aggregate brake distance was imputed")
            if row["full_throttle_distance_pct"] is not None:
                raise ValueError(f"{row['gp']}: aggregate throttle distance was imputed")
        if row["portion_count_total"] <= 0:
            raise ValueError(f"{row['gp']}: missing qualitative portion inventory")


validate_reconciled_inventory_v309()
