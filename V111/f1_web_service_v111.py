"""V111 — small, dependency-free HTTPS-ready web host for the F1 PWA.

Serves the existing V105 interface and a read-only JSON endpoint for the
latest V104 season export. It never fabricates sample championship data.
"""
from __future__ import annotations

import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
WEB_ROOT = ROOT / "V105"
SEASON_FILE = Path(os.environ.get("F1_SEASON_FILE", str(ROOT / "V111" / "data" / "season.json")))


def validate_dashboard(payload: object) -> dict:
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        raise ValueError("Unsupported dashboard schema")
    rounds = payload.get("rounds")
    drivers = payload.get("driver_championship")
    teams = payload.get("team_championship")
    order = payload.get("grand_prix_order")
    if not all(isinstance(value, list) for value in (rounds, drivers, teams, order)):
        raise ValueError("Incomplete dashboard structure")
    if len(drivers) != 18 or len(teams) != 6 or len(rounds) != len(order):
        raise ValueError("Dashboard roster or round count is inconsistent")
    if payload.get("completed_grands_prix") != len(rounds):
        raise ValueError("Dashboard completed round count is inconsistent")
    if any(not isinstance(item, dict) or len(item.get("classification", [])) != 18 for item in rounds):
        raise ValueError("Every round must contain 18 classified cars")
    totals = payload.get("points_totals")
    if not isinstance(totals, dict):
        raise ValueError("Missing points totals")
    try:
        driver_points, team_points = float(totals["drivers"]), float(totals["teams"])
    except (KeyError, TypeError, ValueError):
        raise ValueError("Invalid points totals") from None
    if not (driver_points == driver_points and team_points == team_points):
        raise ValueError("Non-finite points totals")
    if abs(driver_points - team_points) > 0.000001:
        raise ValueError("Driver and constructor points totals differ")
    return payload


class F1Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_ROOT), **kwargs)

    def _json(self, status: int, data: object) -> None:
        body = json.dumps(data, ensure_ascii=False, allow_nan=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health":
            return self._json(200, {"status": "ok", "service": "f1-manager-v111"})
        if path == "/api/season":
            if not SEASON_FILE.is_file():
                return self._json(404, {"error": "no_season", "message": "Aucun championnat publié."})
            try:
                payload = validate_dashboard(json.loads(SEASON_FILE.read_text(encoding="utf-8")))
            except (OSError, json.JSONDecodeError, ValueError) as error:
                return self._json(503, {"error": "invalid_season", "message": str(error)})
            return self._json(200, payload)
        if path.startswith("/api/"):
            return self._json(404, {"error": "not_found"})
        if path == "/":
            self.path = "/index.html"
        return super().do_GET()

    def log_message(self, fmt, *args):
        # Keep hosting logs concise and avoid logging query-string contents.
        super().log_message("%s %s", self.command, urlparse(self.path).path)


def main():
    port = int(os.environ.get("PORT", "10000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), F1Handler)
    print(f"F1 Manager V111 listening on 0.0.0.0:{port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
