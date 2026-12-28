"""V291 — raw pit-lane transit observations, never a V117 loss default.

OpenF1 lane_duration includes the entire pit-lane passage; stop_duration is the
stationary interval. Their difference is transit-only, not net loss versus
staying on track. The result is deliberately named pit_lane_transit_s and is
never bound to RaceConfigV91.pit_lane_loss_s.
"""
from __future__ import annotations

import math
import statistics
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V272.official_race_distance_reference_v272 import get_official_race_distance_v272
from V290.race_weather_reference_v290 import _openf1_race_session_v290, _openf1_get_json_v290


def fetch_openf1_pit_lane_transit_v291(gp: str) -> dict[str, Any]:
    """Return median lane_duration - stop_duration for a supported Race session."""
    if gp not in OFFICIAL_GPS:
        raise ValueError(f"V291 unknown GP: {gp!r}")
    reference = get_official_race_distance_v272(gp)
    year = reference["reference_year"]
    if year < 2024:
        raise ValueError(
            f"V291 OpenF1 stop_duration coverage starts at the 2024 United States GP; "
            f"{gp} reference year is {year}"
        )
    import requests
    session = _openf1_race_session_v290(requests, gp, year)
    session_key = session.get("session_key")
    if type(session_key) is not int:
        raise ValueError(f"V291 no valid OpenF1 Race session key for {gp} {year}")
    rows = _openf1_get_json_v290(
        requests, "https://api.openf1.org/v1/pit", {"session_key": session_key}
    )
    if not isinstance(rows, list):
        raise ValueError(f"V291 OpenF1 pit response is invalid for {gp} {year}")
    transit, lane_values, stop_values, complete_rows = [], [], [], 0
    for row in rows:
        if not isinstance(row, dict):
            continue
        lane, stop = row.get("lane_duration"), row.get("stop_duration")
        if any(isinstance(value, bool) or not isinstance(value, (int, float))
               or not math.isfinite(float(value)) for value in (lane, stop)):
            continue
        lane, stop = float(lane), float(stop)
        if lane <= 0 or stop <= 0 or lane <= stop:
            continue
        complete_rows += 1
        lane_values.append(lane)
        stop_values.append(stop)
        transit.append(lane - stop)
    if not transit:
        raise ValueError(
            f"V291 no valid paired lane_duration/stop_duration observations for {gp} {year}"
        )
    return {
        "gp": gp,
        "season_year": year,
        "session": "R",
        "pit_lane_total_duration_s": round(statistics.median(lane_values), 3),
        "pit_stop_stationary_s": round(statistics.median(stop_values), 3),
        "pit_lane_transit_s": round(statistics.median(transit), 3),
        "sample_count": len(transit),
        "rows_with_both_durations": complete_rows,
        "source": "OpenF1 public historical pit endpoint",
        "source_url": "https://openf1.org/docs/",
        "aggregation": "median per field; transit median(lane_duration - stop_duration)",
        "semantics": "pit_lane_transit_excluding_stationary_time_not_net_loss_vs_on_track",
        "session_key": session_key,
    }



def load_fia_historical_pit_duration_v291(gp: str) -> dict[str, Any]:
    """Load documented total pit-passage medians for the two German references.

    FIA reports publish per-stop DURATION but no separate stationary duration.
    These values are retained as total-passage evidence only.
    """
    historical = {
        "Hockenheim": {
            "season_year": 2019, "pit_lane_total_duration_s": 21.106,
            "sample_count": 73,
            "source": "FIA 2019 German Grand Prix Race Pit Stop Summary",
            "source_url": "https://www.fia.com/sites/default/files/2019_11_ger_f1_r0_timing_racepitstopsummary_v01.pdf",
        },
        "Nürburgring": {
            "season_year": 2020, "pit_lane_total_duration_s": 22.700,
            "sample_count": 33,
            "source": "FIA 2020 Eifel Grand Prix Race Pit Stop Summary",
            "source_url": "https://www.fia.com/sites/default/files/2020_11_ger_f1_r0_timing_racepitstopsummary_v01.pdf",
        },
    }
    if gp not in historical:
        raise ValueError(f"V291 no FIA historical pit report configured for {gp!r}")
    item = historical[gp]
    return {
        "gp": gp, **item, "session": "R",
        "pit_stop_stationary_s": None,
        "pit_lane_transit_s": None,
        "aggregation": "median_of_FIA_per_stop_DURATION",
        "semantics": "total_pit_passage_including_stationary_time_not_transit_only_or_net_loss",
    }


__all__ = ["fetch_openf1_pit_lane_transit_v291", "load_fia_historical_pit_duration_v291"]
