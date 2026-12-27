from __future__ import annotations

import json
import threading
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen

from V111 import f1_web_service_v111 as service
from V114.f1_new_game_setup_v114 import load_official_roster_v114


def test_http_qualifying_grid_uses_first_completed_equal_time():
    server = ThreadingHTTPServer(("127.0.0.1", 0), service.F1Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        roster = load_official_roster_v114()
        attempts = []
        for index, row in enumerate(roster):
            lap = 80.0 if index in (0, 1) else 80.0 + index / 100
            completed = 120.0 if index == 0 else 95.0 if index == 1 else float(index + 10)
            attempts.append({
                "attempt_id": f"observed-{index:02d}",
                "driver_id": row["driver"],
                "lap_time_s": lap,
                "sector_times_s": [lap / 4, lap / 2, lap / 4],
                "completed_at_s": completed,
            })
        payload = {"schema_version": 1, "session": "Q1", "attempts": attempts}
        request = Request(
            f"http://127.0.0.1:{server.server_port}/api/new-game/qualifying/grid",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urlopen(request) as response:
            result = json.load(response)
        assert result["version"] == "V288"
        assert result["roster_source"] == "official_V53_roster"
        assert result["starting_grid"][0]["car_id"] == roster[1]["driver"]
        assert result["starting_grid"][1]["car_id"] == roster[0]["driver"]
        assert [row["position"] for row in result["starting_grid"]] == list(range(1, 19))
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
