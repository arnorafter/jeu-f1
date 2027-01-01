"""V446 — connect continuous two-car duel probes to three playable circuit profiles.

Abu Dhabi and Imola use their existing explicitly provisional gameplay profiles;
Zandvoort uses the V406 geographic centreline candidate with widths unknown.
This module supplies a common V393/V413 duel path without fabricating track
edges or changing the sporting rules.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V393.track_frame_duel_geometry_v393 import (
    TrackCentrelinePointV393, TrackGeometryV393, DuelGeometryAuditV393, _turn_sign_v393,
    audit_track_frame_duel_v393,
)
from V413.continuous_duel_acceptance_v413 import (
    ContinuousDuelAcceptanceV413, audit_continuous_duel_acceptance_v413,
)
from V415.three_circuit_duel_adapter_v415 import load_v406_duel_candidate_v415
from V440.imola_gameplay_circuit_v440 import load_imola_gameplay_circuit_v440
from V442.abu_dhabi_gameplay_circuit_v442 import load_abu_dhabi_gameplay_circuit_v442

CIRCUITS = ("Abu Dhabi", "Zandvoort", "Imola")
CAR_IDS = tuple(f"C{i:02d}" for i in range(18))
KEY_TIMES = (0.0, 2.0, 4.0, 6.0, 8.0)
STABILITY_OFFSETS_M = (6.0, 10.0, 20.0, 30.0, 36.0)


@dataclass(frozen=True)
class CircuitDuelProbeV446:
    circuit_name: str
    track_geometry: TrackGeometryV393
    source_run: LateralMotionRunV377
    geometry_audit: DuelGeometryAuditV393
    continuous_gate: ContinuousDuelAcceptanceV413
    pass_side: str
    turn_station_m: float
    turn_sign: int
    width_evidence: str
    accepted: bool
    provenance: str = "V446_REAL_CIRCUIT_PROFILE_V393_GEOMETRY_V413_CONTINUOUS_GATE"


def load_three_circuit_geometry_v446(circuit_name: str) -> tuple[TrackGeometryV393, str]:
    """Load the common V415 centreline and retain only explicitly provisional width evidence.

    V440/V442 gameplay profiles are loaded as the provenance for their provisional
    uniform corridor assumptions. Their corridor is applied uniformly to the
    corresponding V406 centreline candidate; it is not represented as surveyed
    station-by-station width data.
    """
    base = load_v406_duel_candidate_v415(circuit_name)
    if circuit_name == "Abu Dhabi":
        profile = load_abu_dhabi_gameplay_circuit_v442()
        half_width = 6.0
        status = profile.quality_status
    elif circuit_name == "Zandvoort":
        half_width = None
        status = "centreline_candidate_widths_unknown"
    elif circuit_name == "Imola":
        profile = load_imola_gameplay_circuit_v440()
        half_width = 4.5
        status = profile.quality_status
    else:
        raise ValueError(f"V446 unsupported circuit: {circuit_name}")
    if half_width is None:
        return base, status
    points = tuple(
        TrackCentrelinePointV393(p.distance_m, p.x_m, p.y_m, half_width, half_width)
        for p in base.points
    )
    return TrackGeometryV393(base.circuit_length_m, points), status


def _curvature_rows(track: TrackGeometryV393):
    points = track.points
    rows = []
    for i, point in enumerate(points):
        a, c = points[(i - 1) % len(points)], points[(i + 1) % len(points)]
        ab = math.hypot(point.x_m - a.x_m, point.y_m - a.y_m)
        bc = math.hypot(c.x_m - point.x_m, c.y_m - point.y_m)
        ac = math.hypot(c.x_m - a.x_m, c.y_m - a.y_m)
        cross = ((point.x_m-a.x_m)*(c.y_m-point.y_m)
                 - (point.y_m-a.y_m)*(c.x_m-point.x_m))
        denominator = ab * bc * ac
        if denominator > 1e-8:
            rows.append((point.distance_m, 2.0 * cross / denominator))
    return rows


def select_stable_turn_window_v446(track: TrackGeometryV393) -> tuple[float, int]:
    """Select a strong, locally stable turn direction using V415 probe conventions."""
    candidates = []
    for station, signed_curvature in _curvature_rows(track):
        signs = tuple(_turn_sign_v393(track, station + offset)
                      for offset in STABILITY_OFFSETS_M)
        if signs[0] != 0 and all(sign == signs[0] for sign in signs):
            candidates.append((abs(signed_curvature), station, signs[0]))
    if not candidates:
        raise ValueError("V446 found no stable same-direction turn window")
    _, station, sign = max(candidates, key=lambda row: row[0])
    return station, sign


def build_circuit_duel_motion_v446(
    track: TrackGeometryV393, turn_station_m: float, turn_sign: int,
    pass_side: str, *, sample_step_s: float = 0.5,
) -> LateralMotionRunV377:
    """Create a deterministic QA motion probe around a real centreline turn."""
    if pass_side not in ("inside", "outside"):
        raise ValueError("V446 pass_side must be inside or outside")
    if turn_sign not in (-1, 1):
        raise ValueError("V446 turn_sign must be -1 or +1")
    if sample_step_s <= 0 or abs(8.0 / sample_step_s - round(8.0 / sample_step_s)) > 1e-9:
        raise ValueError("V446 sample_step_s must divide the eight-second probe duration")
    side = -turn_sign if pass_side == "inside" else turn_sign
    times = tuple(round(i * sample_step_s, 9)
                  for i in range(round(8.0 / sample_step_s) + 1))
    attacker_key = tuple(turn_station_m + d for d in (-8.0, 6.0, 20.0, 36.0, 50.0))
    defender_key = tuple(turn_station_m + d for d in (0.0, 10.0, 20.0, 30.0, 40.0))
    offset_key = (0.0, side * 3.4, side * 3.4, side * 3.4, 0.0)

    def interpolate(values, timestamp):
        segment = min(int(timestamp // 2.0), len(KEY_TIMES) - 2)
        ratio = (timestamp - KEY_TIMES[segment]) / 2.0
        return values[segment] + ratio * (values[segment + 1] - values[segment])

    samples = {}
    for index, car_id in enumerate(CAR_IDS):
        if car_id == "C00":
            distances = tuple(interpolate(attacker_key, t) for t in times)
            offsets = tuple(interpolate(offset_key, t) for t in times)
        elif car_id == "C01":
            distances = tuple(interpolate(defender_key, t) for t in times)
            offsets = (0.0,) * len(times)
        else:
            start = turn_station_m + 1200.0 + index * 180.0
            distances = tuple(start + t * 5.0 for t in times)
            offsets = (0.0,) * len(times)
        samples[car_id] = tuple(
            LateralMotionSampleV377(t, d % track.circuit_length_m, 180.0, off)
            for t, d, off in zip(times, distances, offsets)
        )
    return LateralMotionRunV377(track.circuit_length_m, samples)


def run_three_circuit_duel_probe_v446(
    circuit_name: str, pass_side: str, *, sample_step_s: float = 0.5,
    max_subdivisions: int = 4096,
) -> CircuitDuelProbeV446:
    """Run one inside/outside duel on the selected circuit through V393 and V413."""
    track, width_evidence = load_three_circuit_geometry_v446(circuit_name)
    station, turn_sign = select_stable_turn_window_v446(track)
    source = build_circuit_duel_motion_v446(
        track, station, turn_sign, pass_side, sample_step_s=sample_step_s
    )
    lengths = {car_id: 4.5 for car_id in CAR_IDS}
    widths = {car_id: 2.0 for car_id in CAR_IDS}
    geometry = audit_track_frame_duel_v393(
        source, track, attacker_id="C00", defender_id="C01",
        vehicle_length_m_by_car=lengths, vehicle_width_m_by_car=widths,
    )
    gate = audit_continuous_duel_acceptance_v413(
        geometry, vehicle_length_m_by_car=lengths,
        vehicle_width_m_by_car=widths,
        sampled_candidate_accepted=(geometry.overlap_count == 0),
        max_subdivisions=max_subdivisions,
    )
    return CircuitDuelProbeV446(
        circuit_name, track, source, geometry, gate, pass_side,
        station, turn_sign, width_evidence, gate.accepted,
    )


__all__ = [
    "CIRCUITS", "CAR_IDS", "CircuitDuelProbeV446",
    "load_three_circuit_geometry_v446", "select_stable_turn_window_v446",
    "build_circuit_duel_motion_v446", "run_three_circuit_duel_probe_v446",
]
