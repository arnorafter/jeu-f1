"""V292 — strict OpenF1 meeting-to-Race-session resolution."""
from __future__ import annotations

import json
import re
import unicodedata
from typing import Any, Callable
from urllib.request import Request, urlopen



_CIRCUIT_ALIASES = {
    "Abu Dhabi": ("Yas Marina",),
    "Mexico": ("Mexico City",),
    "Canada": ("Montreal",),
    "Brazil": ("São Paulo", "Sao Paulo"),
    "Australia": ("Melbourne",),
    "Silverstone": ("Silverstone",),
    "Monza": ("Monza",),
    "Imola": ("Imola",),
    "Espagne": ("Barcelona", "Barcelona-Catalunya"),
    "Autriche": ("Spielberg",),
    "Hockenheim": ("Hockenheim",),
    "Nürburgring": ("Nürburg", "Nurburgring"),
    "Zandvoort": ("Zandvoort",),
    "Japon": ("Suzuka",),
    "Belgique": ("Spa-Francorchamps",),
    "Bahreïn": ("Sakhir",),
    "États-Unis": ("Austin",),
    "Chine": ("Shanghai",),
}


def _fetch_json(url: str, timeout_s: float = 12.0) -> Any:
    request = Request(url, headers={"Accept": "application/json", "User-Agent": "jeu-f1-openf1-resolver-v292"})
    with urlopen(request, timeout=timeout_s) as response:
        if response.status != 200:
            raise RuntimeError(f"OpenF1 resolver request failed with HTTP {response.status}")
        return json.loads(response.read().decode("utf-8"))


def _normalise(value: str) -> str:
    decomposed = unicodedata.normalize("NFKD", value.casefold())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in decomposed if not unicodedata.combining(c)))


def resolve_openf1_race_session_v292(
    gp: str,
    *,
    reference_year: int | None = None,
    fetch_json: Callable[[str], Any] | None = None,
) -> dict[str, Any]:
    """Resolve exactly one non-cancelled GP meeting and exactly one Race session."""
    if gp not in _CIRCUIT_ALIASES:
        raise ValueError(f"V292 has no approved OpenF1 circuit alias for {gp!r}")
    if reference_year is None:
        from V272.official_race_distance_reference_v272 import get_official_race_distance_v272
        reference_year = get_official_race_distance_v272(gp)["reference_year"]
    if type(reference_year) is not int or reference_year < 2023:
        raise ValueError(f"V292 OpenF1 public meeting lookup is unavailable for reference year {reference_year}")
    request_json = fetch_json or _fetch_json
    meetings_url = f"https://api.openf1.org/v1/meetings?year={reference_year}"
    meetings_payload = request_json(meetings_url)
    if not isinstance(meetings_payload, list):
        raise ValueError("V292 OpenF1 meetings response must be a list")
    aliases = {_normalise(alias) for alias in _CIRCUIT_ALIASES[gp]}
    meetings = [
        row for row in meetings_payload
        if isinstance(row, dict)
        and _normalise(str(row.get("circuit_short_name", ""))) in aliases
        and row.get("is_cancelled") is not True
    ]
    if len(meetings) != 1:
        raise ValueError(
            f"V292 expected exactly one non-cancelled {gp} meeting in {reference_year}; found {len(meetings)}"
        )
    meeting = meetings[0]
    meeting_key = meeting.get("meeting_key")
    if type(meeting_key) is not int:
        raise ValueError(f"V292 {gp} meeting has no numeric meeting_key")
    sessions_url = f"https://api.openf1.org/v1/sessions?meeting_key={meeting_key}"
    sessions_payload = request_json(sessions_url)
    if not isinstance(sessions_payload, list):
        raise ValueError("V292 OpenF1 sessions response must be a list")
    races = [
        row for row in sessions_payload
        if isinstance(row, dict)
        and str(row.get("session_name", "")).casefold() == "race"
        and type(row.get("session_key")) is int
    ]
    if len(races) != 1:
        raise ValueError(
            f"V292 expected exactly one Race session for {gp} meeting {meeting_key}; found {len(races)}"
        )
    race = races[0]
    return {
        "gp": gp,
        "reference_year": reference_year,
        "meeting_key": meeting_key,
        "session_key": race["session_key"],
        "meeting_name": meeting.get("meeting_name"),
        "circuit_short_name": meeting.get("circuit_short_name"),
        "session_name": race.get("session_name"),
        "date_start": race.get("date_start"),
        "provider": "OpenF1",
        "resolution": "unique_non_cancelled_meeting_then_unique_race_session",
    }


__all__ = ["resolve_openf1_race_session_v292"]
