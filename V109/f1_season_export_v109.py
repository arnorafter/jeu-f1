"""V109 — atomic bridge from a live V103 season to the V104 UI contract.

The caller supplies the actual SeasonResultV103 produced by the race engine.
This module does not construct races, infer missing events or modify scoring.
"""
from __future__ import annotations

import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from f1_safety_car_season_v103 import SeasonResultV103
from f1_season_dashboard_v104 import serialize_season_dashboard_v104


def export_live_season_v109(season: SeasonResultV103, destination: str | Path) -> Path:
    """Serialize a completed V103 season and atomically publish the V104 JSON."""
    target = Path(destination)
    if target.suffix.lower() != ".json":
        raise ValueError("V109 destination must be a .json file")
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = serialize_season_dashboard_v104(season)
    temporary_name = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="",
            dir=target.parent, prefix=f".{target.name}.", suffix=".tmp",
            delete=False,
        ) as temporary:
            temporary_name = temporary.name
            temporary.write(payload)
            temporary.flush()
            os.fsync(temporary.fileno())
        os.replace(temporary_name, target)
    finally:
        if temporary_name and os.path.exists(temporary_name):
            os.unlink(temporary_name)
    return target


__all__ = ["export_live_season_v109"]
