"""V186 deterministic GPS projection and car-data synchronization primitives.

Stops before feature allocation: it does not claim to reproduce the missing V178 generator.
"""
from __future__ import annotations
from typing import Iterable
import numpy as np
from scipy.spatial import cKDTree

# Empirical conversion required to align the OpenF1 raw X/Y coordinates with
# the supplied circuit-centreline workbook. The physical unit is not asserted.
OPENF1_GPS_XY_TO_GEOMETRY_SCALE = 0.1


def openf1_gps_xy_to_geometry_units(raw_xy: np.ndarray,
                                    scale: float = OPENF1_GPS_XY_TO_GEOMETRY_SCALE) -> np.ndarray:
    """Convert raw OpenF1 X/Y to the geometry workbook's coordinate scale.

    The default 0.1 factor is empirically established for the inspected source
    workbook; callers using already-converted coordinates must not call this.
    """
    xy = np.asarray(raw_xy, dtype=float)
    if xy.ndim != 2 or xy.shape[1] != 2 or len(xy) == 0:
        raise ValueError("raw GPS coordinates must be a non-empty Nx2 array")
    if not np.isfinite(xy).all() or not np.isfinite(scale) or scale <= 0:
        raise ValueError("GPS coordinates and scale must be finite; scale must be positive")
    return xy * float(scale)


def _kabsch(source: np.ndarray, target: np.ndarray):
    sc, tc = source.mean(axis=0), target.mean(axis=0)
    u, _, vt = np.linalg.svd((source-sc).T @ (target-tc))
    correction = np.eye(2)
    correction[-1, -1] = np.linalg.det(u @ vt)
    rotation = u @ correction @ vt
    return rotation, tc - sc @ rotation


def align_closed_track(gps_xy_m: np.ndarray, centerline_xy_m: np.ndarray,
                       starts: int = 8, max_iterations: int = 40,
                       trim_fraction: float = 0.85):
    """Rigid rotation+translation ICP. No scale fitting or track deformation."""
    gps, line = np.asarray(gps_xy_m, float), np.asarray(centerline_xy_m, float)
    if gps.ndim != 2 or gps.shape[1] != 2 or len(gps) < 20:
        raise ValueError("GPS must contain at least 20 x/y points")
    if line.ndim != 2 or line.shape[1] != 2 or len(line) < 20:
        raise ValueError("centerline must contain at least 20 x/y points")
    if not np.isfinite(gps).all() or not np.isfinite(line).all():
        raise ValueError("coordinates must be finite")
    tree, best = cKDTree(line), None
    for degree in np.linspace(0, 360, starts, endpoint=False):
        a = np.deg2rad(degree)
        r0 = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        transformed = (gps-gps.mean(axis=0)) @ r0 + line.mean(axis=0)
        previous = float("inf")
        for _ in range(max_iterations):
            distances, nearest = tree.query(transformed)
            keep = distances <= np.quantile(distances, trim_fraction)
            rotation, translation = _kabsch(gps[keep], line[nearest[keep]])
            transformed = gps @ rotation + translation
            distances, _ = tree.query(transformed)
            rmse = float(np.sqrt(np.mean(np.sort(distances)[:max(5, int(trim_fraction*len(distances)))]**2)))
            if abs(previous-rmse) < 1e-7:
                break
            previous = rmse
        if best is None or rmse < best[0]:
            best = (rmse, transformed.copy())
    return best[1], best[0]


def project_to_closed_centerline(points_xy_m: np.ndarray, centerline_xy_m: np.ndarray,
                                 candidate_segments: int = 8):
    """Return wrapped curvilinear s, cross-track error, segment index and track length."""
    points, line = np.asarray(points_xy_m, float), np.asarray(centerline_xy_m, float)
    if points.ndim != 2 or points.shape[1] != 2 or len(points) == 0:
        raise ValueError("points must be a non-empty Nx2 array")
    if line.ndim != 2 or line.shape[1] != 2 or len(line) < 3:
        raise ValueError("closed centerline must have at least three points")
    starts, ends = line, np.roll(line, -1, axis=0)
    vectors = ends-starts
    lengths = np.linalg.norm(vectors, axis=1)
    if np.any(lengths <= 1e-9):
        raise ValueError("centerline contains a zero-length segment")
    cumulative = np.r_[0.0, np.cumsum(lengths)]
    total = float(cumulative[-1])
    tree = cKDTree((starts+ends)/2)
    k = min(max(1, int(candidate_segments)), len(line))
    _, candidates = tree.query(points, k=k)
    if k == 1:
        candidates = candidates[:, None]
    out_s, errors, indices = np.empty(len(points)), np.empty(len(points)), np.empty(len(points), int)
    for i, point in enumerate(points):
        ids = np.asarray(candidates[i], int)
        rel = point-starts[ids]
        fraction = np.clip(np.einsum("ij,ij->i", rel, vectors[ids])/(lengths[ids]**2), 0, 1)
        projected = starts[ids] + fraction[:, None]*vectors[ids]
        error = np.linalg.norm(projected-point, axis=1)
        choice = int(np.argmin(error))
        segment = int(ids[choice])
        out_s[i] = (cumulative[segment]+fraction[choice]*lengths[segment]) % total
        errors[i], indices[i] = error[choice], segment
    return out_s, errors, indices, total


def unwrap_lap_distance(wrapped_s_m: Iterable[float], track_length_m: float):
    """Unwrap a single lap and orient distance to increase with sample order."""
    s = np.asarray(list(wrapped_s_m), float)
    if len(s) < 2 or not np.isfinite(s).all():
        raise ValueError("at least two finite projected positions are required")
    if not np.isfinite(track_length_m) or track_length_m <= 0:
        raise ValueError("track length must be positive")
    s = np.mod(s, track_length_m)
    delta = (np.diff(s)+track_length_m/2) % track_length_m-track_length_m/2
    if np.any(np.abs(delta) < 1e-9):
        raise ValueError("duplicate consecutive projected positions")
    direction = "forward" if np.median(delta) > 0 else "reverse"
    if direction == "reverse":
        delta = -delta
    if np.any(delta <= 0):
        raise ValueError("GPS projection reverses or jumps ambiguously within the lap")
    distance = np.r_[0.0, np.cumsum(delta)]
    if distance[-1] > track_length_m*1.25:
        raise ValueError("projected GPS path exceeds 1.25 laps")
    return distance, direction


def synchronize_car_data_to_gps(car_timestamps_s: Iterable[float],
                                gps_timestamps_s: Iterable[float],
                                gps_distance_s_m: Iterable[float],
                                max_gps_gap_s: float = 0.75):
    """Interpolate curvilinear distance onto car_data times; never extrapolate."""
    car_t, gps_t, gps_s = (np.asarray(list(x), float) for x in
                           (car_timestamps_s, gps_timestamps_s, gps_distance_s_m))
    if len(gps_t) < 2 or len(gps_t) != len(gps_s):
        raise ValueError("GPS timestamps and distances must have equal length >=2")
    if len(car_t) == 0 or not all(np.isfinite(x).all() for x in (car_t, gps_t, gps_s)):
        raise ValueError("timestamps and distances must be finite and non-empty")
    if np.any(np.diff(gps_t) <= 0) or np.any(np.diff(car_t) <= 0):
        raise ValueError("timestamps must be strictly increasing")
    if np.any(np.diff(gps_t) > max_gps_gap_s):
        raise ValueError("GPS contains a gap above the configured synchronization limit")
    if car_t[0] < gps_t[0] or car_t[-1] > gps_t[-1]:
        raise ValueError("car_data extends outside GPS coverage; extrapolation is forbidden")
    return np.interp(car_t, gps_t, gps_s)


def split_interval_at_boundaries(s0_m: float, s1_m: float, distance_m: float,
                                 boundaries_m: Iterable[float], track_length_m: float):
    """Split a forward interval at repeated lap/portion boundaries; conserve distance."""
    if not all(np.isfinite(v) for v in (s0_m, s1_m, distance_m, track_length_m)):
        raise ValueError("interval inputs must be finite")
    if track_length_m <= 0 or distance_m < 0 or s1_m <= s0_m:
        raise ValueError("track length/distance invalid or interval not forward")
    base = np.asarray(list(boundaries_m), float)
    if not np.isfinite(base).all():
        raise ValueError("boundaries must be finite")
    cuts = [float(s0_m), float(s1_m)]
    for boundary in np.mod(base, track_length_m):
        for lap in range(int(np.floor((s0_m-boundary)/track_length_m)),
                         int(np.ceil((s1_m-boundary)/track_length_m))+1):
            point = float(boundary+lap*track_length_m)
            if s0_m+1e-9 < point < s1_m-1e-9:
                cuts.append(point)
    cuts = sorted(set(cuts))
    span = s1_m-s0_m
    pieces = [{"s0_m": a, "s1_m": b, "distance_m": distance_m*(b-a)/span,
               "midpoint_s_m": (a+b)/2} for a, b in zip(cuts, cuts[1:])]
    if abs(sum(x["distance_m"] for x in pieces)-distance_m) > 1e-8:
        raise ArithmeticError("interval split failed distance conservation")
    return pieces


def synchronize_car_data_to_gps_with_mask(car_timestamps_s: Iterable[float],
                                          gps_timestamps_s: Iterable[float],
                                          gps_distance_s_m: Iterable[float],
                                          max_gps_gap_s: float = 0.75):
    """Interpolate only where GPS brackets are continuous; return values and validity mask.

    Samples outside GPS coverage or bracketed by a gap above the limit are NaN
    and invalid. Exact GPS timestamps remain usable without interpolation.
    """
    car_t = np.asarray(list(car_timestamps_s), dtype=float)
    gps_t = np.asarray(list(gps_timestamps_s), dtype=float)
    gps_s = np.asarray(list(gps_distance_s_m), dtype=float)
    if len(gps_t) < 2 or len(gps_t) != len(gps_s):
        raise ValueError("GPS timestamps and distances must have equal length >=2")
    if len(car_t) == 0 or not all(np.isfinite(x).all() for x in (car_t, gps_t, gps_s)):
        raise ValueError("timestamps and distances must be finite and non-empty")
    if np.any(np.diff(gps_t) <= 0) or np.any(np.diff(car_t) <= 0):
        raise ValueError("timestamps must be strictly increasing")
    if max_gps_gap_s <= 0:
        raise ValueError("max_gps_gap_s must be positive")
    valid = (car_t >= gps_t[0]) & (car_t <= gps_t[-1])
    right = np.searchsorted(gps_t, car_t, side="left")
    exact = np.zeros(len(car_t), dtype=bool)
    inside = right < len(gps_t)
    exact[inside] = gps_t[right[inside]] == car_t[inside]
    bracketed = valid & ~exact
    left_index = np.clip(right - 1, 0, len(gps_t)-2)
    right_index = left_index + 1
    bracket_gap = gps_t[right_index] - gps_t[left_index]
    valid &= exact | (bracketed & (bracket_gap <= max_gps_gap_s))
    result = np.full(len(car_t), np.nan, dtype=float)
    result[valid] = np.interp(car_t[valid], gps_t, gps_s)
    return result, valid
