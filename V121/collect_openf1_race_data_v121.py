#!/usr/bin/env python3
"""V121: collect OpenF1 session_type=Race data (main races and sprint races), without imputations."""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

BASE_URL = "https://api.openf1.org/v1"
ENDPOINTS = (
    "drivers",
    "laps",
    "stints",
    "pit",
    "weather",
    "race_control",
    "intervals",
    "position",
)
PAGE_SIZE = 1000
MIN_REQUEST_INTERVAL_SECONDS = 0.40
USER_AGENT = "jeu-f1-manager-v121/1.0 (public OpenF1 data collection)"


def _request_json(url: str, *, opener=urllib.request.urlopen,
                  sleeper: Callable[[float], None] = time.sleep) -> list[dict[str, Any]]:
    """Fetch one OpenF1 JSON page with retry/backoff for transient failures."""
    for attempt in range(6):
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with opener(request, timeout=60) as response:
                payload = json.loads(response.read().decode("utf-8"))
            if not isinstance(payload, list):
                raise ValueError(f"OpenF1 returned a non-list payload for {url}")
            return payload
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return []
            if error.code != 429 and error.code < 500:
                raise
            retry_after = error.headers.get("Retry-After")
            delay = float(retry_after) if retry_after else min(2 ** attempt, 30)
            if attempt == 5:
                raise
            sleeper(delay)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
            if attempt == 5:
                raise
            sleeper(min(2 ** attempt, 30))
    raise RuntimeError(f"OpenF1 request failed after retries: {url}")


def _paged_fetch(endpoint: str, filters: dict[str, Any], *,
                 fetch_json: Callable[[str], list[dict[str, Any]]]) -> list[dict[str, Any]]:
    """Fetch one complete filtered endpoint response.

    OpenF1's documented REST filters are data attributes; limit/offset are not
    documented pagination parameters and can be interpreted as invalid filters.
    The collector therefore requests the endpoint's full response directly.
    """
    url = f"{BASE_URL}/{endpoint}?{urllib.parse.urlencode(filters)}"
    return fetch_json(url)


def collect_race_data(year: int, output: str | Path, *,
                      fetch_json: Callable[[str], list[dict[str, Any]]] | None = None,
                      sleeper: Callable[[float], None] = time.sleep) -> dict[str, Any]:
    """Collect every OpenF1 session_type=Race for a year, including Sprint-named sessions.

The raw archive preserves both kinds; downstream GP-reference consumers must
filter session_name == "Race" to exclude sprint sessions.
"""
    if fetch_json is None:
        last_request = [0.0]

        def throttled(url: str) -> list[dict[str, Any]]:
            elapsed = time.monotonic() - last_request[0]
            if last_request[0] and elapsed < MIN_REQUEST_INTERVAL_SECONDS:
                sleeper(MIN_REQUEST_INTERVAL_SECONDS - elapsed)
            result = _request_json(url, sleeper=sleeper)
            last_request[0] = time.monotonic()
            return result
        fetch_json = throttled

    meetings = _paged_fetch("meetings", {"year": year}, fetch_json=fetch_json)
    meeting_by_key = {row.get("meeting_key"): row for row in meetings}
    sessions: list[dict[str, Any]] = []
    # OpenF1 sessions are discovered per meeting_key; the sessions endpoint
    # does not expose a year filter. Filter Race locally to avoid false empties.
    for meeting_key in meeting_by_key:
        meeting_sessions = _paged_fetch(
            "sessions", {"meeting_key": meeting_key}, fetch_json=fetch_json
        )
        sessions.extend(
            row for row in meeting_sessions
            if str(row.get("session_type", "")).strip().lower() == "race"
        )
    if not sessions:
        raise RuntimeError(f"No Race sessions were returned by OpenF1 for {year}")

    session_rows: list[dict[str, Any]] = []
    payloads: dict[str, list[dict[str, Any]]] = {}
    errors: list[dict[str, str]] = []

    for session in sorted(sessions, key=lambda row: (row.get("date_start") or "", row.get("session_key", 0))):
        session_key = session.get("session_key")
        if session_key is None:
            errors.append({"session": str(session), "endpoint": "sessions", "error": "missing session_key"})
            continue
        meeting = meeting_by_key.get(session.get("meeting_key"), {})
        session_id = str(session_key)
        session_rows.append({"session": session, "meeting": meeting})
        for endpoint in ENDPOINTS:
            try:
                payloads[f"{session_id}/{endpoint}.json"] = _paged_fetch(
                    endpoint, {"session_key": session_key}, fetch_json=fetch_json
                )
            except Exception as error:  # retain the session and report every endpoint failure
                errors.append({
                    "session_key": session_id,
                    "endpoint": endpoint,
                    "error": f"{type(error).__name__}: {error}",
                })

    manifest = {
        "schema": "jeu-f1-openf1-race-archive-v121",
        "year": year,
        "source": "OpenF1 public API",
        "source_base_url": BASE_URL,
        "collected_at_utc": datetime.now(timezone.utc).isoformat(),
        "session_type_filter": "Race",
        "session_name_filter": "none; raw session_type=Race records are retained",
        "meeting_count": len(meetings),
        "race_session_count": len(session_rows),
        "endpoints": list(ENDPOINTS),
        "sessions": session_rows,
        "row_counts": {name: len(rows) for name, rows in payloads.items()},
        "errors": errors,
        "limitations": [
            "Raw API records only; no missing values are imputed.",
            "A 2024 race session is not automatically equivalent to a custom championship circuit.",
            "This archive does not itself approve lap-count, fuel, setup-optimum or game-balance parameters.",
            "OpenF1 session_type=Race includes main Race and Sprint-named sessions; raw sessions are both retained.",
            "Consumers building Grand Prix-only references must filter session_name == Race; V123 applies this filter.",
        ],
    }
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        archive.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
        for name, rows in payloads.items():
            archive.writestr(f"data/{name}", json.dumps(rows, ensure_ascii=False, separators=(",", ":")))
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, default=2024)
    parser.add_argument("--output", type=Path, default=Path("data/openf1-race-2024.zip"))
    args = parser.parse_args()
    manifest = collect_race_data(args.year, args.output)
    print(json.dumps({
        "output": str(args.output),
        "meeting_count": manifest["meeting_count"],
        "race_session_count": manifest["race_session_count"],
        "endpoint_file_count": len(manifest["row_counts"]),
        "total_rows": sum(manifest["row_counts"].values()),
        "errors": manifest["errors"],
    }, ensure_ascii=False, indent=2))
    if manifest["errors"]:
        print("Collection completed with endpoint errors; review manifest.json.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
