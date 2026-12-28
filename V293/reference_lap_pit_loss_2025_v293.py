"""V293 independent 2025 pit-loss cross-check from Reference Lap event pages.

The published laps-based lane loss includes the pit event. For V91's separate
tyre-change term, subtract the per-stop stationary duration where published.
This remains third-party corroboration, not an automatic V264 binding.
"""
from __future__ import annotations

import math
import re
import statistics
from html import unescape
from typing import Any
from urllib.parse import urljoin

EVENT_ROUNDS_2025 = {
    "Australia": 1, "Chine": 2, "Japon": 3, "Bahreïn": 4,
    "Imola": 7, "Espagne": 9, "Canada": 10, "Autriche": 11,
    "Silverstone": 12, "Belgique": 13, "Zandvoort": 15,
    "Monza": 16, "États-Unis": 19, "Mexico": 20,
    "Brazil": 21, "Abu Dhabi": 24,
}
BASE_URL = "https://www.referencelap.racing/seasons/2025/events/"


def _seconds_v293(value: str) -> float | None:
    match = re.search(r"(-?\d+(?:\.\d+)?)", unescape(value or ""))
    if not match:
        return None
    result = float(match.group(1))
    return result if math.isfinite(result) else None


def parse_reference_lap_event_v293(html: str, gp: str, round_number: int) -> dict[str, Any]:
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")
    chosen = None
    required = {"lap", "driver", "under", "lane loss", "pit-lane time", "stationary", "counted"}
    for table in soup.find_all("table"):
        rows = table.find_all("tr")
        if not rows:
            continue
        headers = [cell.get_text(" ", strip=True).casefold() for cell in rows[0].find_all(["th", "td"])]
        if required.issubset(set(headers)):
            chosen = (headers, rows[1:])
            break
    if chosen is None:
        raise ValueError(f"V293 could not find pit-stop table for {gp} 2025")
    headers, rows = chosen
    idx = {name: headers.index(name) for name in required}
    accepted = []
    for row in rows:
        cells = [cell.get_text(" ", strip=True) for cell in row.find_all(["td", "th"])]
        if len(cells) <= max(idx.values()):
            continue
        under = cells[idx["under"]].casefold()
        counted = cells[idx["counted"]].casefold()
        lane_loss = _seconds_v293(cells[idx["lane loss"]])
        stationary = _seconds_v293(cells[idx["stationary"]])
        if under != "green" or counted != "yes" or lane_loss is None:
            continue
        accepted.append({
            "lap": cells[idx["lap"]],
            "driver": cells[idx["driver"]],
            "lane_loss_including_stationary_s": round(lane_loss, 3),
            "stationary_s": round(stationary, 3) if stationary is not None else None,
            "pit_lane_loss_excluding_stationary_s": (
                round(lane_loss - stationary, 3) if stationary is not None else None
            ),
            "pit_lane_time_s": _seconds_v293(cells[idx["pit-lane time"]]),
            "counted": True,
        })
    adjusted = [
        row["pit_lane_loss_excluding_stationary_s"]
        for row in accepted
        if row["pit_lane_loss_excluding_stationary_s"] is not None
    ]
    gross = [row["lane_loss_including_stationary_s"] for row in accepted]
    url = urljoin(BASE_URL, str(round_number))
    return {
        "gp": gp, "season_year": 2025, "round": round_number,
        "source": "Reference Lap, derived from Jolpica F1 API and OpenF1",
        "source_url": url,
        "source_license": "CC BY-NC-SA 4.0; non-commercial use",
        "counted_green_stop_count": len(accepted),
        "stationary_available_count": len(adjusted),
        "median_lane_loss_including_stationary_s": round(statistics.median(gross), 3) if gross else None,
        "median_pit_lane_loss_excluding_stationary_s": round(statistics.median(adjusted), 3) if adjusted else None,
        "records": accepted,
        "status": "candidate_crosscheck" if len(adjusted) >= 3 else "insufficient_stationary_sample",
        "method": "per-stop published laps-based lane loss minus that same stop's stationary duration; median of counted green stops",
        "limitations": [
            "third-party derived timing dataset, not FIA official calibration",
            "stationary time is missing for some stops and those rows are excluded from adjusted median",
            "single 2025 season; small sample counts require caution",
        ],
    }


def collect_reference_lap_2025_v293(gp: str) -> dict[str, Any]:
    if gp not in EVENT_ROUNDS_2025:
        raise ValueError(f"V293 has no 2025 event for {gp}")
    import requests
    round_number = EVENT_ROUNDS_2025[gp]
    url = urljoin(BASE_URL, str(round_number))
    response = requests.get(url, timeout=30, headers={"User-Agent": "F1-simulation-research/1.0"})
    response.raise_for_status()
    return parse_reference_lap_event_v293(response.text, gp, round_number)


__all__ = ["EVENT_ROUNDS_2025", "parse_reference_lap_event_v293", "collect_reference_lap_2025_v293"]
