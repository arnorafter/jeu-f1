"""V459 — generate live physical duel audits from explicit simulation inputs.

This is the V161 -> V377 -> V454 -> V451 runtime bridge. It never derives
physical movement from lap-time gaps and never invents car or track data.
Every lap input must carry 18-car dynamics/targets and reviewed duel dimensions.
"""
from __future__ import annotations

from math import isfinite
from typing import Any, Mapping, Sequence

from V161.f1_time_step_motion_engine_v161 import (
    CarDynamicsV161, TrackProfileV161, TrackSpeedPointV161,
    simulate_motion_v161,
)
from V377.lateral_motion_v377 import LateralTargetV377, evolve_lateral_motion_v377
from V454.track_geometry_source_adapter_v454 import load_track_geometry_v454
from V451.time_step_four_wheel_runtime_adapter_v451 import (
    audit_time_step_four_wheel_limits_v451,
)


def _mapping(value: Any, label: str) -> Mapping:
    if not isinstance(value, Mapping):
        raise ValueError(f"V459 {label} must be a mapping")
    return value


def _positive(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"V459 {label} must be numeric")
    result = float(value)
    if not isfinite(result) or result <= 0:
        raise ValueError(f"V459 {label} must be finite and positive")
    return result


def _approved_dimensions(
    dimensions_by_car: Mapping[str, Any], all_ids: set[str], duel_ids: set[str],
) -> tuple[dict[str, float], dict[str, float], dict[str, float], dict[str, float]]:
    if set(dimensions_by_car) != all_ids:
        raise ValueError("V459 requires reviewed length and width dimensions for all 18 cars")
    lengths, widths, wheelbases, axle_widths = {}, {}, {}, {}
    for car_id in sorted(all_ids):
        row = _mapping(dimensions_by_car[car_id], f"dimensions for {car_id}")
        if row.get("approval_status") != "APPROVED_FOR_RUNTIME":
            raise ValueError(f"V459 dimensions for {car_id} are not approved for runtime")
        evidence = _mapping(row.get("evidence"), f"dimension evidence for {car_id}")
        required_fields = ("vehicle_length_m", "vehicle_width_m")
        if car_id in duel_ids:
            required_fields += ("wheelbase_m", "axle_track_width_m")
        for field in required_fields:
            value = _positive(row.get(field), f"{car_id}.{field}")
            item = _mapping(evidence.get(field), f"{car_id}.{field} evidence")
            if not all(str(item.get(k, "")).strip() for k in (
                "source_name", "source_url", "source_date", "checked_on", "reviewer"
            )):
                raise ValueError(f"V459 {car_id}.{field} has incomplete source evidence")
            if not str(item["source_url"]).startswith(("https://", "http://")):
                raise ValueError(f"V459 {car_id}.{field} evidence URL is invalid")
            if item.get("unit") != "m":
                raise ValueError(f"V459 {car_id}.{field} evidence must use metres")
            if field == "vehicle_length_m":
                lengths[car_id] = value
            elif field == "vehicle_width_m":
                widths[car_id] = value
            elif field == "wheelbase_m":
                wheelbases[car_id] = value
            elif field == "axle_track_width_m":
                axle_widths[car_id] = value
    return lengths, widths, wheelbases, axle_widths


def generate_live_physical_duel_audits_v459(
    circuit: str,
    lap_inputs: Mapping[str, Any],
    *,
    known_car_ids: Sequence[str],
) -> tuple[dict[str, Any], ...]:
    """Build timestamped V451/V448 audits for explicit active duels in one lap."""
    ids = tuple(known_car_ids)
    if len(ids) != 18 or len(set(ids)) != 18:
        raise ValueError("V459 requires exactly 18 unique live car IDs")
    if not isinstance(circuit, str) or not circuit.strip():
        raise ValueError("V459 circuit name is required")
    data = _mapping(lap_inputs, "lap inputs")

    raw_profile = data.get("track_speed_profile")
    if not isinstance(raw_profile, Sequence) or isinstance(raw_profile, (str, bytes)):
        raise ValueError("V459 requires an explicit track speed profile")
    speed_points = tuple(
        TrackSpeedPointV161(_positive(item[0], "track distance") if item[0] != 0 else 0.0,
                            _positive(item[1], "track speed limit"))
        for item in raw_profile
        if isinstance(item, Sequence) and not isinstance(item, (str, bytes)) and len(item) == 2
    )
    if len(speed_points) != len(raw_profile):
        raise ValueError("V459 track speed profile rows must be [distance_m, speed_limit_kmh]")
    geometry, geometry_metadata = load_track_geometry_v454(circuit)
    if abs(float(data.get("circuit_length_m", 0)) - geometry.circuit_length_m) > 1e-6:
        raise ValueError("V459 speed profile and approved V454 geometry lengths differ")
    track = TrackProfileV161(geometry.circuit_length_m, speed_points)

    dynamics_raw = _mapping(data.get("car_dynamics_by_id"), "18-car dynamics")
    if set(dynamics_raw) != set(ids):
        raise ValueError("V459 requires explicit dynamics for all 18 live cars")
    dynamics = []
    for car_id in ids:
        row = _mapping(dynamics_raw[car_id], f"dynamics for {car_id}")
        dynamics.append(CarDynamicsV161(
            car_id=car_id,
            max_accel_mps2=_positive(row.get("max_accel_mps2"), f"{car_id}.max_accel_mps2"),
            max_brake_mps2=_positive(row.get("max_brake_mps2"), f"{car_id}.max_brake_mps2"),
            max_speed_kmh=_positive(row.get("max_speed_kmh"), f"{car_id}.max_speed_kmh"),
            response_s=_positive(row.get("response_s", 0.35), f"{car_id}.response_s"),
            initial_speed_kmh=_positive(row.get("initial_speed_kmh"), f"{car_id}.initial_speed_kmh"),
            initial_distance_m=float(row.get("initial_distance_m", 0.0)),
        ))

    duration_s = _positive(data.get("duration_s"), "duration_s")
    dt_s = _positive(data.get("dt_s", 0.05), "dt_s")
    motion = simulate_motion_v161(track, dynamics, duration_s=duration_s, dt_s=dt_s)

    targets_raw = _mapping(data.get("lateral_targets_by_car"), "18-car lateral targets")
    caps_raw = _mapping(data.get("max_lateral_speed_mps_by_car"), "18-car lateral speed limits")
    if set(targets_raw) != set(ids) or set(caps_raw) != set(ids):
        raise ValueError("V459 requires explicit lateral targets and speed limits for all 18 cars")
    targets = {}
    caps = {}
    for car_id in ids:
        rows = targets_raw[car_id]
        if not isinstance(rows, Sequence) or isinstance(rows, (str, bytes)):
            raise ValueError(f"V459 lateral targets for {car_id} must be a sequence")
        targets[car_id] = tuple(
            LateralTargetV377(float(row[0]), float(row[1]))
            for row in rows
            if isinstance(row, Sequence) and not isinstance(row, (str, bytes)) and len(row) == 2
        )
        if len(targets[car_id]) != len(rows):
            raise ValueError(f"V459 lateral targets for {car_id} must be [timestamp_s, offset_m]")
        caps[car_id] = _positive(caps_raw[car_id], f"{car_id} lateral speed limit")
    lateral_run = evolve_lateral_motion_v377(motion, targets, caps)

    pairs = data.get("active_duels")
    if not isinstance(pairs, Sequence) or isinstance(pairs, (str, bytes)):
        raise ValueError("V459 active_duels must be an explicit sequence of two-car pairs")
    audits = []
    seen = set()
    engaged_car_ids: set[str] = set()
    normalized_pairs = []
    for pair in pairs:
        if not isinstance(pair, Sequence) or isinstance(pair, (str, bytes)) or len(pair) != 2:
            raise ValueError("V459 each active duel must identify exactly two cars")
        attacker, defender = pair
        if attacker not in ids or defender not in ids or attacker == defender:
            raise ValueError("V459 active duel references invalid cars")
        key = tuple(sorted((attacker, defender)))
        if key in seen:
            raise ValueError("V459 duplicate active duel")
        seen.add(key)
        duel_ids = {attacker, defender}
        if engaged_car_ids.intersection(duel_ids):
            raise ValueError(
                "V459 supports independent two-car duels only; a car cannot belong to "
                "two simultaneous duels in the same audit window"
            )
        engaged_car_ids.update(duel_ids)
        normalized_pairs.append((attacker, defender))

    if normalized_pairs:
        raw_dimensions = _mapping(data.get("vehicle_dimensions_by_car"), "approved vehicle dimensions")
        lengths, widths, wheelbases, axle_widths = _approved_dimensions(
            raw_dimensions, set(ids), engaged_car_ids
        )

    for attacker, defender in normalized_pairs:
        result = audit_time_step_four_wheel_limits_v451(
            motion, geometry, targets, caps,
            attacker_id=attacker, defender_id=defender,
            vehicle_length_m_by_car=lengths,
            vehicle_width_m_by_car=widths,
            wheelbase_m_by_car=wheelbases,
            axle_track_width_m_by_car=axle_widths,
        )
        if result.wheel_audit is None:
            raise ValueError(f"V459 wheel audit unavailable: {result.status}")
        audits.append({
            "attacker_id": attacker, "defender_id": defender,
            "status": result.status, "accepted": result.accepted,
            "checked_timestamps": result.checked_timestamps,
            "wheel_audit": {
                "violation_count": result.wheel_audit.violation_count,
                "sampled_rule_passed": result.wheel_audit.sampled_rule_passed,
                "checked_car_frames": result.wheel_audit.checked_car_frames,
            },
            "provenance": "V459_V161_V377_V454_V451_V448",
            "geometry_source": geometry_metadata,
        })
    return tuple(audits)


__all__ = ["generate_live_physical_duel_audits_v459"]
