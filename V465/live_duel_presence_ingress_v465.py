"""V465 — live duel-presence detection for all 18 championship circuits.

V465 consumes the existing V92 18-circuit passing-window catalogue and the
synchronized V158 runtime stream. It reports only that two cars entered a
duel window; it does not decide whether an overtake succeeds. The existing
V54/V55 success calculator and all sporting coefficients remain untouched.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from f1_intralap_window_detector_v92 import (
    PassWindowV92, WindowCrossingV92, detect_window_crossings_v92,
    load_windows_v92,
)
from V157.f1_race_progress_stream_v157 import (
    CarProgressTickV157, ProgressStreamV157, to_v92_samples_v157,
)
from V158.f1_runtime_progress_recorder_v158 import (
    RaceProgressRecorderV158, RuntimeCarStateV158, RuntimeSnapshotV158,
)

WINDOWS_PATH = Path(__file__).resolve().parents[1] / "V92" / "V92_pass_windows_18.csv"
SCAN_INTERVAL_S = 0.5
CIRCUIT_ALIASES = {"Australia": "Australie", "Brazil": "Brésil"}


@dataclass
class LiveDuelPresenceIngressV465:
    session_id: str
    circuit: str
    circuit_length_m: float
    car_ids: tuple[str, ...]
    publish: Callable[[str, Sequence[WindowCrossingV92]], object]
    provenance: str = "SIMULATION_GENERATED"
    windows_path: Path = WINDOWS_PATH
    windows: tuple[PassWindowV92, ...] = field(init=False)
    window_circuit: str = field(init=False)
    recorder: RaceProgressRecorderV158 = field(init=False)
    _published: set[tuple[int, str, str, str]] = field(default_factory=set, init=False)
    _last_scan_timestamp_s: float = field(default=-1.0, init=False)
    _ticks_by_lap: dict[int, list[CarProgressTickV157]] = field(default_factory=dict, init=False)
    _latest_laps: tuple[int, ...] = field(default=(), init=False)
    _snapshot_count: int = field(default=0, init=False)
    _seen_by_lap: dict[int, set[str]] = field(default_factory=dict, init=False)
    _passed_by_lap: dict[int, set[str]] = field(default_factory=dict, init=False)
    _completed_laps: set[int] = field(default_factory=set, init=False)

    def __post_init__(self) -> None:
        if not self.session_id.strip() or not self.circuit.strip() or not callable(self.publish):
            raise ValueError("V465 requires a session, circuit and publish callback")
        if len(self.car_ids) != 18 or len(set(self.car_ids)) != 18:
            raise ValueError("V465 requires exactly 18 unique car IDs")
        self.windows = tuple(load_windows_v92(self.windows_path))
        self.window_circuit = CIRCUIT_ALIASES.get(self.circuit, self.circuit)
        eligible = tuple(w for w in self.windows if w.circuit == self.window_circuit and w.race_eligible)
        if len(eligible) != 1:
            raise ValueError(f"V465 requires exactly one existing eligible duel window for {self.circuit}")
        if not eligible[0].calibration_status.strip():
            raise ValueError(f"V465 duel window calibration status is missing for {self.circuit}")
        self.recorder = RaceProgressRecorderV158(
            self.circuit, self.circuit_length_m, self.car_ids,
            provenance=self.provenance,
        )

    @property
    def window(self) -> PassWindowV92:
        return next(w for w in self.windows if w.circuit == self.window_circuit and w.race_eligible)

    def record_snapshot(self, snapshot: RuntimeSnapshotV158) -> None:
        """Record one globally timestamped runtime frame without synthesizing motion."""
        self.recorder.record_snapshot(snapshot)
        for row in snapshot.cars:
            self._ticks_by_lap.setdefault(row.lap, []).append(CarProgressTickV157(
                row.car_id, row.lap, snapshot.timestamp_s, row.distance_m,
                row.speed_kmh, row.throttle_pct, row.brake_pct,
                row.lateral_error_m, row.lateral_offset_m,
            ))
        active_ids = {row.car_id for row in snapshot.cars}
        for seen in self._seen_by_lap.values():
            seen.intersection_update(active_ids)
        for passed in self._passed_by_lap.values():
            passed.intersection_update(active_ids)
        for row in snapshot.cars:
            seen = self._seen_by_lap.setdefault(row.lap, set())
            if row.car_id not in seen:
                self._completed_laps.discard(row.lap)
                seen.add(row.car_id)
            if row.distance_m >= self.window.entry_distance_m:
                self._passed_by_lap.setdefault(row.lap, set()).add(row.car_id)
            for prior_lap, prior_seen in self._seen_by_lap.items():
                if prior_lap < row.lap and row.car_id in prior_seen:
                    self._passed_by_lap.setdefault(prior_lap, set()).add(row.car_id)
        self._latest_laps = tuple(sorted({row.lap for row in snapshot.cars}))
        self._snapshot_count += 1

    def record_rows_and_detect(
        self, timestamp_s: float, car_rows: Sequence[Mapping[str, Any]], *, race_laps: int
    ) -> dict[str, Any]:
        """Record V373 runtime rows and detect duel presence at the V92 window."""
        rows = []
        for row in car_rows:
            if not isinstance(row, Mapping):
                raise ValueError("V465 runtime car rows must be mappings")
            required = ("car_id", "lap", "distance_m", "speed_kmh")
            if any(key not in row for key in required):
                raise ValueError("V465 runtime car row is missing identity or progress")
            rows.append(RuntimeCarStateV158(
                str(row["car_id"]), int(row["lap"]), float(row["distance_m"]),
                float(row["speed_kmh"]), float(row.get("throttle_pct", 0.0)),
                float(row.get("brake_pct", 0.0)), float(row.get("lateral_error_m", 0.0)),
                row.get("lateral_offset_m"),
            ))
        self.record_snapshot(RuntimeSnapshotV158(float(timestamp_s), tuple(rows)))
        if not any(row.distance_m >= self.window.entry_distance_m for row in rows):
            return self._summary((), 0)
        if float(timestamp_s) - self._last_scan_timestamp_s < SCAN_INTERVAL_S:
            return self._summary((), 0)
        self._last_scan_timestamp_s = float(timestamp_s)
        return self.detect_and_publish(race_laps=race_laps)

    def detect_and_publish(self, *, race_laps: int) -> dict[str, Any]:
        """Detect close entry crossings; deliberately does not resolve pass success."""
        if type(race_laps) is not int or race_laps < 1:
            raise ValueError("V465 race_laps must be a positive integer")
        crossings = []
        # Keep the V92 detector scoped to lap groups in the newest frame. The
        # V158 recorder still validates the complete session stream, while this
        # per-lap index avoids sorting and rescanning the full race every tick.
        for actual_lap in self._latest_laps:
            if actual_lap > race_laps or actual_lap in self._completed_laps:
                continue
            ticks = self._ticks_by_lap.get(actual_lap, ())
            if len(ticks) < 2:
                continue
            stream = ProgressStreamV157(
                self.circuit, self.circuit_length_m, self.car_ids,
                tuple(ticks), self.provenance,
            )
            samples = to_v92_samples_v157(stream)
            lap_samples = [replace(sample, lap=1) for sample in samples]
            local = detect_window_crossings_v92(
                self.window_circuit, lap_samples, self.windows, race_laps=1,
            )
            crossings.extend(
                WindowCrossingV92(
                    actual_lap, self.circuit, item.window_id,
                    item.attacker_car_id, item.defender_car_id,
                    item.observed_gap_s, item.crossing_source,
                )
                for item in local
            )
            seen = self._seen_by_lap.get(actual_lap, set())
            passed = self._passed_by_lap.get(actual_lap, set())
            if seen and seen.issubset(passed):
                self._completed_laps.add(actual_lap)
        fresh = []
        for crossing in crossings:
            key = (
                crossing.lap, crossing.window_id,
                crossing.attacker_car_id, crossing.defender_car_id,
            )
            if key not in self._published:
                fresh.append(crossing)
        publish_result = self.publish(self.session_id, tuple(fresh)) if fresh else None
        self._published.update(
            (item.lap, item.window_id, item.attacker_car_id, item.defender_car_id)
            for item in fresh
        )
        accepted = (
            publish_result.get("accepted", len(fresh))
            if isinstance(publish_result, Mapping) else len(fresh)
        )
        return self._summary(tuple(fresh), int(accepted), publish_result)

    def _summary(
        self, crossings: Sequence[WindowCrossingV92], accepted: int,
        publish_result: object = None,
    ) -> dict[str, Any]:
        return {
            "version": "V465",
            "session_id": self.session_id,
            "circuit": self.circuit,
            "window_id": self.window.window_id,
            "snapshots": self._snapshot_count,
            "duels_detected": len(crossings),
            "duels_published": accepted,
            "outcomes_resolved": False,
            "success_calculator_modified": False,
            "provenance": "V92_18_WINDOWS_V157_V158_RUNTIME",
            "publish_result": publish_result,
        }


__all__ = ["LiveDuelPresenceIngressV465", "WINDOWS_PATH"]
