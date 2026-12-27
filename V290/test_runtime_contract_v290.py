from __future__ import annotations

import json
import threading
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from V111 import f1_web_service_v111 as service
from V114.f1_new_game_setup_v114 import load_official_roster_v114


def post(server, path, payload):
    request = Request(
        f"http://127.0.0.1:{server.server_port}{path}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request) as response:
        return json.load(response)


def make_attempt(session, driver, lap, completed, attempt_id):
    return {
        "attempt_id": attempt_id,
        "driver_id": driver,
        "lap_time_s": lap,
        "sector_times_s": [20.0, 40.0, lap - 60.0],
        "completed_at_s": completed,
    }


def test_real_http_api_applies_chronological_tie_break_to_q1_and_grid():
    server = ThreadingHTTPServer(("127.0.0.1", 0), service.F1Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        roster = load_official_roster_v114()
        ids = [row["driver"] for row in roster]
        q1 = [
            make_attempt("Q1", ids[i], 80.0 + (i + 1) / 10, 100.0 + i, f"q1-{i}")
            for i in range(18)
        ]
        q1[8] = make_attempt("Q1", ids[8], 80.9, 150.0, "q1-cutoff-later")
        q1[9] = make_attempt("Q1", ids[9], 80.9, 120.0, "q1-cutoff-earlier")
        classification = post(server, "/api/new-game/qualifying/classification", {
            "schema_version": 1, "session": "Q1", "attempts": q1,
        })
        assert classification["version"] == "V290"
        assert classification["drivers"][8]["driver_id"] == ids[9]

        q2_qualifiers = [row["driver_id"] for row in classification["drivers"][:9]]
        q2 = [
            make_attempt("Q2", driver, 78.0 + index / 100, 200.0 + index, f"q2-{index}")
            for index, driver in enumerate(q2_qualifiers)
        ]
        grid = post(server, "/api/new-game/qualifying/grid", {
            "schema_version": 1, "q1_attempts": q1, "q2_attempts": q2,
        })
        assert grid["version"] == "V290"
        assert grid["grid"][8]["driver"] == ids[9]
        assert grid["grid"][9]["driver"] == ids[8]
        assert [row["position"] for row in grid["grid"]] == list(range(1, 19))
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def test_real_http_api_rejects_missing_observed_completion_time():
    server = ThreadingHTTPServer(("127.0.0.1", 0), service.F1Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        roster = load_official_roster_v114()
        first = make_attempt("Q1", roster[0]["driver"], 80.0, 100.0, "missing-time")
        second = make_attempt("Q1", roster[1]["driver"], 80.0, 110.0, "known-time")
        del first["completed_at_s"]
        with __import__("pytest").raises(HTTPError) as caught:
            post(server, "/api/new-game/qualifying/classification", {
                "schema_version": 1, "session": "Q1", "attempts": [first, second],
            })
        assert caught.value.code == 400
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
