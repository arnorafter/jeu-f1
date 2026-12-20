"""V124 — extract real Safety Car lap windows from archived OpenF1 race control.

Only explicit physical Safety Car messages are accepted. VSC messages are
excluded. The result is a factual interval input for V99; it does not invent
a game Safety Car probability, restart policy, or release-lapped-cars choice.
"""
from __future__ import annotations

import json
import re
import unicodedata
import zipfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

GAME_GP_TO_MEETING = {
    "Abu Dhabi": ("Abu Dhabi Grand Prix",),
    "Mexico": ("Mexico City Grand Prix",),
    "Canada": ("Canadian Grand Prix",),
    "Brazil": ("São Paulo Grand Prix", "Sao Paulo Grand Prix"),
    "Australia": ("Australian Grand Prix",),
    "Silverstone": ("British Grand Prix",),
    "Monza": ("Italian Grand Prix",),
    "Imola": ("Emilia Romagna Grand Prix",),
    "Espagne": ("Spanish Grand Prix",),
    "Autriche": ("Austrian Grand Prix",),
    "Hockenheim": (),
    "Nürburgring": (),
    "Zandvoort": ("Dutch Grand Prix",),
    "Japon": ("Japanese Grand Prix",),
    "Belgique": ("Belgian Grand Prix",),
    "Bahreïn": ("Bahrain Grand Prix",),
    "États-Unis": ("United States Grand Prix",),
    "Chine": ("Chinese Grand Prix",),
}

def _norm(value: Any) -> str:
    return " ".join(
        unicodedata.normalize("NFKD", str(value or "").casefold())
        .encode("ascii", "ignore").decode("ascii").split()
    )

def _lap(row: dict[str, Any]) -> int | None:
    value = row.get("lap_number")
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if int(value) != value or value < 1:
        return None
    return int(value)

@dataclass(frozen=True)
class SafetyCarWindowV124:
    start_lap: int
    end_lap: int
    source_session_key: str
    incident_id: str
    deployment_message: str
    call_in_message: str

    def to_v99_interval(self):
        # Local import keeps V124 usable as a standalone archive inspector.
        from f1_safety_car_schedule_v99 import SafetyCarIntervalV99
        return SafetyCarIntervalV99(self.start_lap, self.end_lap, self.incident_id)

def extract_safety_car_windows_v124(rows: list[dict[str, Any]], session_key: Any,
                                     race_laps: int) -> tuple[SafetyCarWindowV124, ...]:
    """Pair explicit DEPLOYED / IN THIS LAP messages; never infer missing laps."""
    if not isinstance(race_laps, int) or race_laps < 2:
        raise ValueError("Race distance must be an integer of at least two laps")
    events = []
    for index, row in enumerate(rows):
        message = str(row.get("message") or "").strip()
        upper = message.upper()
        if not message or "VIRTUAL SAFETY CAR" in upper or re.search(r"\bVSC\b", upper):
            continue
        if "SAFETY CAR" not in upper:
            continue
        lap = _lap(row)
        if lap is None or lap > race_laps:
            continue
        if "DEPLOYED" in upper:
            events.append((lap, index, "DEPLOY", message))
        elif "IN THIS LAP" in upper and ("SAFETY CAR" in upper):
            events.append((lap, index, "IN_THIS_LAP", message))
    events.sort(key=lambda item: (item[0], item[1]))
    windows = []
    pending = None
    sequence = 0
    for lap, index, kind, message in events:
        if kind == "DEPLOY":
            # A second deployment before call-in means the earlier interval
            # is incomplete/ambiguous; retain only the latest explicit start.
            pending = (lap, message)
            continue
        if pending is None:
            continue
        start, deployment_message = pending
        pending = None
        if lap <= start or lap > race_laps:
            continue
        sequence += 1
        windows.append(SafetyCarWindowV124(
            start_lap=start,
            end_lap=lap,
            source_session_key=str(session_key),
            incident_id=f"openf1-{session_key}-sc-{sequence}",
            deployment_message=deployment_message,
            call_in_message=message,
        ))
    return tuple(windows)

def build_safety_car_reference_v124(archive_path: str | Path) -> dict[str, Any]:
    with zipfile.ZipFile(archive_path) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        sessions = [
            item for item in manifest.get("sessions", [])
            if str(item.get("session", {}).get("session_name", "")).casefold() == "race"
        ]
        rounds = []
        for gp, aliases in GAME_GP_TO_MEETING.items():
            wanted = {_norm(alias) for alias in aliases}
            selected = [
                item for item in sessions
                if _norm(item.get("meeting", {}).get("meeting_name")) in wanted
            ]
            profiles = []
            for item in selected:
                session = item.get("session", {})
                key = session.get("session_key")
                # OpenF1 session metadata does not consistently publish total_laps.
                # Derive the bound from the observed lap endpoint, not a calendar guess.
                try:
                    lap_rows = json.loads(archive.read(f"data/{key}/laps.json"))
                except KeyError:
                    lap_rows = []
                if not isinstance(lap_rows, list):
                    raise ValueError(f"Malformed OpenF1 archive member: data/{key}/laps.json")
                observed_laps = [
                    _lap(row) for row in lap_rows
                    if isinstance(row, dict) and _lap(row) is not None
                ]
                race_laps = max(observed_laps, default=None)
                member = f"data/{key}/race_control.json"
                try:
                    rows = json.loads(archive.read(member))
                except KeyError:
                    rows = []
                if not isinstance(rows, list):
                    raise ValueError(f"Malformed OpenF1 archive member: {member}")
                valid_rows = [row for row in rows if isinstance(row, dict)]
                windows = extract_safety_car_windows_v124(valid_rows, key, race_laps) if race_laps else ()
                profiles.append({
                    "session_key": str(key),
                    "race_laps": race_laps,
                    "race_control_rows": len(valid_rows),
                    "safety_car_windows": [asdict(window) for window in windows],
                    "unpaired_safety_car_messages": sum(
                        1 for row in valid_rows
                        if "SAFETY CAR" in str(row.get("message") or "").upper()
                        and "VIRTUAL SAFETY CAR" not in str(row.get("message") or "").upper()
                    ) - 2 * len(windows),
                })
            rounds.append({"gp": gp, "sessions": profiles})
        return {
            "schema": "jeu-f1-safety-car-reference-v124",
            "source": "OpenF1 archived race-control messages",
            "source_year": manifest.get("year"),
            "usage_policy": "factual candidate intervals only; no probability or game-rule inference",
            "grand_prix": rounds,
        }

def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", default="data/openf1-race-2024.zip")
    parser.add_argument("--output", default="data/openf1-safety-car-reference-v124.json")
    args = parser.parse_args()
    report = build_safety_car_reference_v124(args.archive)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "grand_prix": len(report["grand_prix"]),
        "sessions": sum(len(gp["sessions"]) for gp in report["grand_prix"]),
        "safety_car_windows": sum(
            len(session["safety_car_windows"])
            for gp in report["grand_prix"] for session in gp["sessions"]
        ),
        "output": args.output,
    }, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
