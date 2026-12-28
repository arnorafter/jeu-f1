"""V295 — auditable pit-lane source coverage for the official 18-GP calendar.

This diagnostic calls the existing V294 provider and reports evidence coverage.
It never fills missing values, estimates a fallback, or changes V264 readiness.
"""
from __future__ import annotations

from typing import Any, Callable

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V294.openf1_pit_lane_pool_v294 import DEFAULT_YEARS, fetch_openf1_pit_lane_transit_pool_v294


def audit_official_pit_lane_coverage_v295(
    *,
    provider: Callable[[str, tuple[int, ...]], dict[str, Any]] | None = None,
    years: tuple[int, ...] = DEFAULT_YEARS,
) -> dict[str, Any]:
    """Return one evidence row per official GP; failures remain unresolved."""
    if not isinstance(years, tuple) or not years or any(type(y) is not int or y < 2023 for y in years):
        raise ValueError("V295 years must be a non-empty tuple of integer years from 2023 onward")
    if len(set(years)) != len(years):
        raise ValueError("V295 years must not contain duplicates")
    source = provider or fetch_openf1_pit_lane_transit_pool_v294
    rows = []
    for gp in OFFICIAL_GPS:
        try:
            result = source(gp, years=years)
            if not isinstance(result, dict):
                raise ValueError("V294 provider returned a non-object result")
            value = result.get("pit_lane_loss_s")
            provenance = result.get("pit_lane_source")
            if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
                raise ValueError("V294 provider returned no valid positive transit duration")
            if not isinstance(provenance, dict):
                raise ValueError("V294 provider returned no provenance object")
            sample_count = provenance.get("sample_count")
            if type(sample_count) is not int or sample_count <= 0:
                raise ValueError("V294 provenance has no positive integer sample_count")
            if provenance.get("aggregation") != "median(lane_duration - stop_duration)":
                raise ValueError("V294 provenance does not identify the approved transit aggregation")
            if provenance.get("semantics") != "pit_lane_transit_excluding_stationary_tyre_change_not_net_loss_vs_on_track":
                raise ValueError("V294 provenance does not identify the approved transit semantics")
            rows.append({
                "gp": gp, "status": "sourced",
                "pit_lane_transit_s": round(float(value), 3),
                "sample_count": sample_count,
                "years_requested": list(years),
                "race_sessions": provenance.get("race_sessions", []),
                "skipped_years": provenance.get("skipped_years", []),
                "aggregation": provenance.get("aggregation"),
                "semantics": provenance.get("semantics"),
            })
        except (ValueError, RuntimeError, OSError) as error:
            rows.append({
                "gp": gp, "status": "unresolved", "pit_lane_transit_s": None,
                "sample_count": 0, "years_requested": list(years),
                "race_sessions": [], "skipped_years": [], "error": str(error),
            })
    sourced = sum(row["status"] == "sourced" for row in rows)
    return {
        "schema_version": 1, "audit_version": "V295", "source_version": "V294",
        "grand_prix_count": len(OFFICIAL_GPS), "sourced_count": sourced,
        "unresolved_count": len(OFFICIAL_GPS) - sourced,
        "ready_for_simulation": sourced == len(OFFICIAL_GPS),
        "values_are_fallbacks": False,
        "semantics": "pit_lane_transit_excluding_stationary_tyre_change_not_net_loss_vs_on_track",
        "years_requested": list(years), "grand_prix": rows,
    }


__all__ = ["audit_official_pit_lane_coverage_v295"]
