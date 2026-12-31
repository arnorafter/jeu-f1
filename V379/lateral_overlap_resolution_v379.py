"""V379 — bounded lateral separation resolver for V377/V378 scenarios.

The resolver applies deterministic outward shifts in signed lateral coordinates
when caller-supplied rectangular envelopes overlap longitudinally. It requires
per-car adjustment budgets and dimensions. Optional lateral bounds are also
caller-supplied. This is a geometric scenario resolver, not vehicle dynamics,
race strategy, or a sporting rule.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Mapping

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377


@dataclass(frozen=True)
class UnresolvedConflictV379:
    timestamp_s: float
    car_left: str
    car_right: str
    remaining_lateral_deficit_m: float


@dataclass(frozen=True)
class LateralResolutionV379:
    run: LateralMotionRunV377
    adjusted_samples: int
    unresolved_conflicts: tuple[UnresolvedConflictV379, ...]
    iterations_used: int
    provenance: str = "BOUNDED_GEOMETRIC_LATERAL_RESOLUTION"


def resolve_lateral_overlaps_v379(
    run: LateralMotionRunV377,
    *,
    vehicle_length_m_by_car: Mapping[str, float],
    vehicle_width_m_by_car: Mapping[str, float],
    max_lateral_adjustment_m_by_car: Mapping[str, float],
    lateral_bounds_m_by_car: Mapping[str, tuple[float, float]] | None = None,
    max_iterations: int = 100,
) -> LateralResolutionV379:
    """Separate overlapping lateral envelopes within explicit per-car budgets.

    For a longitudinally overlapping pair, the car currently on the lower
    lateral coordinate is moved further left and the other further right.
    Equal-offset ties use sorted car IDs for deterministic reproducibility.
    If budgets/bounds prevent sufficient separation, the conflict is reported.
    """
    if run.provenance != "SIMULATION_GENERATED_WITH_EXPLICIT_LATERAL_TARGETS":
        raise ValueError("V379 requires explicit V377 lateral-motion provenance")
    ids = set(run.samples_by_car)
    if len(ids) != 18:
        raise ValueError("V379 requires exactly 18 cars")
    for mapping, label in (
        (vehicle_length_m_by_car, "length"),
        (vehicle_width_m_by_car, "width"),
        (max_lateral_adjustment_m_by_car, "adjustment budget"),
    ):
        if set(mapping) != ids:
            raise ValueError(f"V379 requires a {label} for every car")
    if lateral_bounds_m_by_car is not None and set(lateral_bounds_m_by_car) != ids:
        raise ValueError("V379 bounds must cover exactly the 18 cars when supplied")
    if not isinstance(max_iterations, int) or max_iterations <= 0:
        raise ValueError("V379 max_iterations must be a positive integer")
    for cid in ids:
        vals = (vehicle_length_m_by_car[cid], vehicle_width_m_by_car[cid],
                max_lateral_adjustment_m_by_car[cid])
        if not all(isfinite(x) for x in vals) or vals[0] <= 0 or vals[1] <= 0 or vals[2] < 0:
            raise ValueError("V379 dimensions must be positive and budgets non-negative")
        if lateral_bounds_m_by_car is not None:
            low, high = lateral_bounds_m_by_car[cid]
            if not isfinite(low) or not isfinite(high) or low >= high:
                raise ValueError("V379 lateral bounds must be finite and ordered")

    ordered_ids = sorted(ids)
    reference = run.samples_by_car[ordered_ids[0]]
    if not reference:
        raise ValueError("V379 cannot resolve an empty stream")
    timestamps = tuple(row.timestamp_s for row in reference)
    for cid in ordered_ids:
        rows = run.samples_by_car[cid]
        if tuple(row.timestamp_s for row in rows) != timestamps:
            raise ValueError("V379 requires identical synchronized timestamps")
        if any(not isfinite(row.distance_m) or not isfinite(row.lateral_offset_m)
               for row in rows):
            raise ValueError("V379 positions must be finite")

    new_rows = {cid: [] for cid in ordered_ids}
    unresolved = []
    adjusted_count = 0
    iterations_used = 0
    for sample_index, timestamp in enumerate(timestamps):
        offsets = {cid: run.samples_by_car[cid][sample_index].lateral_offset_m
                   for cid in ordered_ids}
        original = dict(offsets)
        for iteration in range(max_iterations):
            changed = False
            for i, car_a in enumerate(ordered_ids):
                a = run.samples_by_car[car_a][sample_index]
                for car_b in ordered_ids[i + 1:]:
                    b = run.samples_by_car[car_b][sample_index]
                    raw = abs(a.distance_m - b.distance_m)
                    longitudinal_gap = min(raw, run.circuit_length_m - raw)
                    longitudinal_required = (
                        vehicle_length_m_by_car[car_a] + vehicle_length_m_by_car[car_b]
                    ) / 2.0
                    if longitudinal_gap >= longitudinal_required:
                        continue
                    lateral_required = (
                        vehicle_width_m_by_car[car_a] + vehicle_width_m_by_car[car_b]
                    ) / 2.0
                    if abs(offsets[car_a] - offsets[car_b]) >= lateral_required:
                        continue

                    if offsets[car_a] < offsets[car_b] or (
                        offsets[car_a] == offsets[car_b] and car_a < car_b
                    ):
                        left_id, right_id = car_a, car_b
                    else:
                        left_id, right_id = car_b, car_a
                    deficit = lateral_required - (
                        offsets[right_id] - offsets[left_id]
                    )
                    def capacity(cid, direction):
                        budget = max_lateral_adjustment_m_by_car[cid] - abs(
                            offsets[cid] - original[cid]
                        )
                        if lateral_bounds_m_by_car is None:
                            bound = float("inf")
                        elif direction < 0:
                            bound = offsets[cid] - lateral_bounds_m_by_car[cid][0]
                        else:
                            bound = lateral_bounds_m_by_car[cid][1] - offsets[cid]
                        return max(0.0, min(budget, bound))

                    left_cap = capacity(left_id, -1)
                    right_cap = capacity(right_id, 1)
                    if left_cap + right_cap <= 0:
                        continue
                    left_move = min(left_cap, deficit / 2.0)
                    right_move = min(right_cap, deficit / 2.0)
                    remainder = deficit - left_move - right_move
                    if remainder > 0:
                        extra_left = min(left_cap - left_move, remainder)
                        left_move += extra_left
                        remainder -= extra_left
                    if remainder > 0:
                        extra_right = min(right_cap - right_move, remainder)
                        right_move += extra_right
                    if left_move + right_move > 0:
                        offsets[left_id] -= left_move
                        offsets[right_id] += right_move
                        changed = True
            iterations_used = max(iterations_used, iteration + 1)
            if not changed:
                break

        for i, car_a in enumerate(ordered_ids):
            a = run.samples_by_car[car_a][sample_index]
            for car_b in ordered_ids[i + 1:]:
                b = run.samples_by_car[car_b][sample_index]
                raw = abs(a.distance_m - b.distance_m)
                longitudinal_gap = min(raw, run.circuit_length_m - raw)
                longitudinal_required = (
                    vehicle_length_m_by_car[car_a] + vehicle_length_m_by_car[car_b]
                ) / 2.0
                lateral_required = (
                    vehicle_width_m_by_car[car_a] + vehicle_width_m_by_car[car_b]
                ) / 2.0
                lateral_gap = abs(offsets[car_a] - offsets[car_b])
                if longitudinal_gap < longitudinal_required and lateral_gap < lateral_required:
                    left_id, right_id = sorted((car_a, car_b),
                                               key=lambda cid: (offsets[cid], cid))
                    unresolved.append(UnresolvedConflictV379(
                        timestamp, left_id, right_id, lateral_required - lateral_gap
                    ))
        for cid in ordered_ids:
            source = run.samples_by_car[cid][sample_index]
            if abs(offsets[cid] - original[cid]) > 1e-12:
                adjusted_count += 1
            new_rows[cid].append(LateralMotionSampleV377(
                source.timestamp_s, source.distance_m, source.speed_kmh, offsets[cid]
            ))

    resolved_run = LateralMotionRunV377(
        run.circuit_length_m, {cid: tuple(rows) for cid, rows in new_rows.items()}
    )
    return LateralResolutionV379(
        resolved_run, adjusted_count, tuple(unresolved), iterations_used
    )


__all__ = ["UnresolvedConflictV379", "LateralResolutionV379",
           "resolve_lateral_overlaps_v379"]
