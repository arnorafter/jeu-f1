#!/usr/bin/env python3
"""V122 — inspect the archived OpenF1 race dataset and publish a factual coverage report."""
from __future__ import annotations
import argparse
import json
import re
import unicodedata
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any

GAME_CALENDAR = [
    ("Abu Dhabi", ("abu dhabi", "yas marina")),
    ("Mexico", ("mexico", "hermanos rodriguez")),
    ("Canada", ("canada", "canadian", "montreal", "gilles villeneuve")),
    ("Brazil", ("brazil", "brazilian", "sao paulo", "interlagos")),
    ("Australia", ("australia", "australian", "melbourne", "albert park")),
    ("Great Britain", ("great britain", "british", "silverstone")),
    ("Monza", ("italian", "monza")),
    ("Imola", ("emilia romagna", "imola")),
    ("Spain", ("spanish", "barcelona", "catalunya")),
    ("Austria", ("austrian", "spielberg", "red bull ring")),
    ("Hockenheim", ("hockenheim",)),
    ("Nurburgring", ("nurburgring", "nürburgring")),
    ("Netherlands", ("dutch", "netherlands", "zandvoort")),
    ("Japan", ("japanese", "japan", "suzuka")),
    ("Spa", ("belgian grand prix", "spa-francorchamps")),
    ("Bahrain", ("bahrain", "sakhir")),
    ("USA", ("united states", "austin", "cota")),
    ("China", ("chinese", "china", "shanghai")),
]
ENDPOINTS = ("drivers", "laps", "stints", "pit", "weather", "race_control", "intervals", "position")

def _norm(value: Any) -> str:
    plain = unicodedata.normalize("NFKD", str(value or "").lower()).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", " ", plain).strip()

def summarize_archive(archive_path: str | Path) -> dict[str, Any]:
    with zipfile.ZipFile(archive_path) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        sessions = manifest.get("sessions", [])
        session_summaries = []
        session_names = Counter()
        meeting_names = set()
        endpoint_totals = Counter()
        nonempty_files = 0
        for item in sessions:
            session = item.get("session", {})
            meeting = item.get("meeting", {})
            session_key = str(session.get("session_key"))
            meeting_name = meeting.get("meeting_name") or meeting.get("meeting_official_name") or "Unknown meeting"
            meeting_names.add(meeting_name)
            session_name = session.get("session_name") or "Unknown session"
            session_names[session_name] += 1
            rows = {}
            for endpoint in ENDPOINTS:
                name = f"data/{session_key}/{endpoint}.json"
                if name in archive.namelist():
                    count = len(json.loads(archive.read(name)))
                else:
                    count = 0
                rows[endpoint] = count
                endpoint_totals[endpoint] += count
                if count:
                    nonempty_files += 1
            session_summaries.append({
                "session_key": session_key,
                "meeting_name": meeting_name,
                "location": meeting.get("location"),
                "country_name": meeting.get("country_name"),
                "date_start": session.get("date_start"),
                "session_name": session_name,
                "session_type": session.get("session_type"),
                "rows_by_endpoint": rows,
                "total_rows": sum(rows.values()),
            })
        coverage = []
        all_names = " | ".join(_norm(x) for x in meeting_names)
        for circuit, aliases in GAME_CALENDAR:
            matched = sorted(name for name in meeting_names if any(f" {_norm(alias)} " in f" {_norm(name)} " for alias in aliases))
            coverage.append({"game_circuit": circuit, "status": "matched" if matched else "not_in_2024_archive", "source_meetings": matched})
        return {
            "schema": "jeu-f1-openf1-coverage-v122",
            "source_archive": str(archive_path),
            "source_year": manifest.get("year"),
            "source": manifest.get("source"),
            "meeting_count": manifest.get("meeting_count", len(meeting_names)),
            "session_count": len(sessions),
            "session_name_counts": dict(sorted(session_names.items())),
            "endpoint_row_totals": dict(endpoint_totals),
            "total_rows": sum(endpoint_totals.values()),
            "nonempty_endpoint_files": nonempty_files,
            "source_errors": manifest.get("errors", []),
            "calendar_coverage": coverage,
            "sessions": session_summaries,
            "interpretation_limits": [
                "The archive records OpenF1 session labels; session_type=Race can include sprint-race sessions. Inspect session_name before treating a session as a Grand Prix.",
                "2024 source data are not a complete 18-circuit historical set: missing circuits remain explicitly unmatched.",
                "Raw telemetry is evidence for calibration, not permission to change validated game rules or coefficients.",
                "No lap-time equivalence, fuel model, setup optimum, tyre degradation coefficient or game balance is inferred by this report."
            ]
        }

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", default="data/openf1-race-2024.zip")
    parser.add_argument("--output", default="data/openf1-race-2024-summary.json")
    args = parser.parse_args()
    report = summarize_archive(args.archive)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "sessions": report["session_count"],
        "total_rows": report["total_rows"],
        "session_name_counts": report["session_name_counts"],
        "matched_game_circuits": sum(x["status"] == "matched" for x in report["calendar_coverage"]),
        "missing_game_circuits": [x["game_circuit"] for x in report["calendar_coverage"] if x["status"] != "matched"],
        "source_errors": len(report["source_errors"]),
        "output": args.output,
    }, ensure_ascii=False, indent=2))
    if report["source_errors"]:
        return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
