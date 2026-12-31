"""V378 — conservative pairwise overlap check using explicit car envelopes.

The check operates in track-local longitudinal/lateral coordinates. Dimensions
are caller inputs; this module does not invent a car width or length. Because
V377 has no lap counter, longitudinal separation is circular within one lap.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Mapping

from V377.lateral_motion_v377 import LateralMotionRunV377


@dataclass(frozen=True)
class CarEnvelopeV378:
    car_id: str
    length_m: float
    width_m: float

    def validate(self) -> None:
        if not self.car_id or not all(isfinite(v) for v in (self.length_m, self.width_m)):
            raise ValueError("V378 envelope requires an ID and finite dimensions")
        if self.length_m <= 0 or self.width_m <= 0:
            raise ValueError("V378 car dimensions must be positive")


@dataclass(frozen=True)
class PotentialOverlapV378:
    timestamp_s: float
    car_a: str
    car_b: str
    longitudinal_separation_m: float
    lateral_separation_m: float


def detect_potential_overlaps_v378(
    run: LateralMotionRunV377,
    envelopes_by_car: Mapping[str, CarEnvelopeV378],
) -> tuple[PotentialOverlapV378, ...]:
    """Report pairs whose local rectangular envelopes overlap at a shared tick.

    This is a conservative 2D local-coordinate test, not a collision response
    solver. Longitudinal separation uses shortest circular distance on the
    supplied circuit because the V377 stream does not include lap counters.
    """
    car_ids = set(run.samples_by_car)
    if len(car_ids) != 18 or set(envelopes_by_car) != car_ids:
        raise ValueError("V378 requires envelopes for exactly the 18 cars")
    for car_id, envelope in envelopes_by_car.items():
        envelope.validate()
        if envelope.car_id != car_id:
            raise ValueError("V378 envelope key and car ID must match")
    if not isfinite(run.circuit_length_m) or run.circuit_length_m <= 0:
        raise ValueError("V378 circuit length must be positive and finite")

    ordered_ids = sorted(car_ids)
    reference = run.samples_by_car[ordered_ids[0]]
    if not reference:
        raise ValueError("V378 cannot inspect an empty motion stream")
    timestamps = tuple(sample.timestamp_s for sample in reference)
    if any(not isfinite(t) for t in timestamps) or any(
        b <= a for a, b in zip(timestamps, timestamps[1:])
    ):
        raise ValueError("V378 timestamps must increase strictly")

    for car_id in ordered_ids:
        rows = run.samples_by_car[car_id]
        if tuple(row.timestamp_s for row in rows) != timestamps:
            raise ValueError("V378 requires synchronized samples for all cars")
        for row in rows:
            if not all(isfinite(v) for v in (
                row.timestamp_s, row.distance_m, row.lateral_offset_m
            )):
                raise ValueError("V378 motion samples must be finite")
            if not 0 <= row.distance_m < run.circuit_length_m:
                raise ValueError("V378 distance must lie within one circuit lap")

    overlaps = []
    for index, timestamp in enumerate(timestamps):
        for i, car_a in enumerate(ordered_ids):
            a = run.samples_by_car[car_a][index]
            env_a = envelopes_by_car[car_a]
            for car_b in ordered_ids[i + 1:]:
                b = run.samples_by_car[car_b][index]
                env_b = envelopes_by_car[car_b]
                raw_gap = abs(a.distance_m - b.distance_m)
                longitudinal = min(raw_gap, run.circuit_length_m - raw_gap)
                lateral = abs(a.lateral_offset_m - b.lateral_offset_m)
                if (longitudinal < (env_a.length_m + env_b.length_m) / 2
                        and lateral < (env_a.width_m + env_b.width_m) / 2):
                    overlaps.append(PotentialOverlapV378(
                        timestamp, car_a, car_b, longitudinal, lateral
                    ))
    return tuple(overlaps)


__all__ = ["CarEnvelopeV378", "PotentialOverlapV378",
           "detect_potential_overlaps_v378"]
