"""V464 — explicit synchronized telemetry ingress for live geometric duels.

The ingress accepts externally supplied 18-car snapshots. It does not derive
motion from V101 lap clocks, standings, or time gaps. The caller must identify
the provenance and provide approved passing-window geometry and driver context.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Mapping, Sequence

from V155.f1_geometric_duel_resolution_v155 import (
    DriverDuelContextV155, GeometricDuelResultV155,
    PassingWindowGeometryV155, resolve_geometric_duels_v155,
)
from V157.f1_race_progress_stream_v157 import to_v92_samples_v157
from V158.f1_runtime_progress_recorder_v158 import (
    RaceProgressRecorderV158, RuntimeSnapshotV158,
)
from V462.duel_result_signal_adapter_v462 import duel_results_to_signals_v462


@dataclass
class LiveDuelTelemetryIngressV464:
    session_id: str
    circuit: str
    circuit_length_m: float
    car_ids: tuple[str, ...]
    windows: tuple[PassingWindowGeometryV155, ...]
    driver_context: Mapping[str, DriverDuelContextV155]
    publish: Callable[[str, Sequence[GeometricDuelResultV155]], object]
    provenance: str = "REAL_SYNCHRONIZED_TELEMETRY"

    def __post_init__(self) -> None:
        if not self.session_id.strip() or not callable(self.publish):
            raise ValueError("V464 requires a live session ID and publish callback")
        if len(self.car_ids) != 18 or len(set(self.car_ids)) != 18:
            raise ValueError("V464 requires exactly 18 unique car IDs")
        if set(self.driver_context) != set(self.car_ids):
            raise ValueError("V464 requires driver context for every car")
        if not self.windows:
            raise ValueError("V464 requires approved passing-window geometry")
        if self.provenance not in {"REAL_SYNCHRONIZED_TELEMETRY", "SIMULATION_GENERATED"}:
            raise ValueError("V464 telemetry provenance is not recognized")
        self.recorder = RaceProgressRecorderV158(
            self.circuit, self.circuit_length_m, self.car_ids,
            provenance=self.provenance,
        )

    def record_snapshot(self, snapshot: RuntimeSnapshotV158) -> None:
        """Accept one globally synchronized snapshot containing all 18 cars."""
        self.recorder.record_snapshot(snapshot)

    def resolve_and_publish(self, *, race_laps: int) -> dict:
        """Resolve only measured entry/exit crossings, then publish explicit results."""
        stream = self.recorder.build_stream()
        samples = to_v92_samples_v157(stream)
        results = resolve_geometric_duels_v155(
            self.circuit, samples, self.windows, self.driver_context,
            race_laps=race_laps, source=stream.provenance,
        )
        # Validate the exact output contract before passing it to the live session.
        signals = duel_results_to_signals_v462(results)
        accepted = self.publish(self.session_id, results) if results else None
        return {
            "session_id": self.session_id,
            "snapshots": len({tick.timestamp_s for tick in stream.ticks}),
            "provenance": stream.provenance,
            "duels_resolved": len(results),
            "signals_validated": len(signals),
            "publish_result": accepted,
        }


__all__ = ["LiveDuelTelemetryIngressV464"]
