"""V399 — privacy-preserving F1Archive qualifying telemetry audit.

Fetches six clean qualifying laps for Zandvoort, Hockenheim and Nürburgring,
aligns their original-resolution position samples with the V182 rigid ICP gate,
and writes only aggregate metrics/provenance. Raw telemetry stays in memory and
is discarded; it is never written to the repository or output JSON.

F1Archive API: https://f1archive.org/docs
"""
from __future__ import annotations

import argparse
import json
import math
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np

from scipy.spatial import cKDTree

# Kept numerically identical to V182 so this audit also runs against the PR
# merge base without depending on historical modules outside the branch.
COORDINATE_SCALE_TO_METERS = 0.1
MAX_ALIGNMENT_RMSE_M = 10.0
MIN_CENTERLINE_COVERAGE_PCT = 95.0
MIN_DIRECTION_CONSISTENCY_PCT = 95.0


def _kabsch(source: np.ndarray, target: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    source_center = source.mean(axis=0)
    target_center = target.mean(axis=0)
    x, y = source - source_center, target - target_center
    u, _, vt = np.linalg.svd(x.T @ y)
    correction = np.eye(2)
    correction[-1, -1] = np.linalg.det(u @ vt)
    rotation = u @ correction @ vt
    return rotation, target_center - source_center @ rotation


def rigid_icp_alignment(points_m: np.ndarray, centerline_m: np.ndarray) -> dict[str, float]:
    if len(points_m) < 20 or len(centerline_m) < 100:
        raise ValueError("Insufficient GPS or centreline points")
    tree = cKDTree(centerline_m)
    best = None
    for degrees in range(0, 360, 45):
        angle = np.deg2rad(degrees)
        r0 = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
        transformed = (points_m - points_m.mean(axis=0)) @ r0 + centerline_m.mean(axis=0)
        previous = float("inf")
        for _ in range(25):
            distances, nearest = tree.query(transformed, k=1)
            keep = distances <= np.quantile(distances, 0.85)
            rotation, translation = _kabsch(points_m[keep], centerline_m[nearest[keep]])
            transformed = points_m @ rotation + translation
            distances, _ = tree.query(transformed, k=1)
            trimmed = np.sort(distances)[:max(5, int(0.85 * len(distances)))]
            rmse = float(np.sqrt(np.mean(trimmed**2)))
            if abs(previous - rmse) < 1e-5:
                break
            previous = rmse
        distances, nearest = tree.query(transformed, k=1)
        trimmed = np.sort(distances)[:max(5, int(0.85 * len(distances)))]
        score = float(np.sqrt(np.mean(trimmed**2)))
        if best is None or score < best[0]:
            best = (score, distances, nearest)
    _, distances, nearest = best
    unique = np.sort(np.unique(nearest))
    gaps = np.diff(np.r_[unique, unique[0] + len(centerline_m)])
    coverage = 100.0 * (1.0 - float(np.max(gaps)) / len(centerline_m))
    delta = np.diff(nearest)
    forward = np.mod(delta, len(centerline_m))
    backward = np.mod(-delta, len(centerline_m))
    direction = 100.0 * max(float(np.mean(forward < len(centerline_m) / 2)),
                            float(np.mean(backward < len(centerline_m) / 2)))
    return {
        "alignment_rmse_m": round(float(np.sqrt(np.mean(distances**2))), 3),
        "median_distance_m": round(float(np.median(distances)), 3),
        "p95_distance_m": round(float(np.quantile(distances, 0.95)), 3),
        "centerline_coverage_pct": round(coverage, 3),
        "direction_consistency_pct": round(direction, 3),
    }


def path_length(points: np.ndarray) -> float:
    return float(np.linalg.norm(np.diff(points, axis=0), axis=1).sum()
                 + np.linalg.norm(points[-1] - points[0]))

API_ROOT = "https://f1archive.org/api/v1"
USER_AGENT = "jeu-f1-track-geometry-research/1.0 (read-only; contact via repository)"
MAX_RMSE_M = 10.0
MIN_COVERAGE_PCT = 95.0
MIN_DIRECTION_PCT = 95.0
SIXTY_SECONDS_NS = 60_000_000_000


@dataclass(frozen=True)
class SessionSpec:
    circuit: str
    year: int
    event: str
    session: str
    source_url: str


SESSIONS = (
    SessionSpec("Abu Dhabi", 2024, "abu-dhabi", "qualifying",
                "https://www.f1archive.org/seasons/2024/abu-dhabi/qualifying?tab=data"),
    SessionSpec("Zandvoort", 2024, "dutch", "qualifying",
                "https://www.f1archive.org/seasons/2024/dutch/qualifying?tab=data"),
    SessionSpec("Hockenheim", 2019, "german", "qualifying",
                "https://www.f1archive.org/seasons/2019/german/qualifying?tab=data"),
    SessionSpec("Nürburgring", 2020, "eifel", "qualifying",
                "https://www.f1archive.org/seasons/2020/eifel/qualifying?tab=data"),
)


class F1ArchiveClient:
    """Small read-only API client with conservative retries and rate-limit pauses."""

    def __init__(self, opener=None, sleep=time.sleep, timeout_s: float = 30.0, request_delay_s: float = 0.35):
        self._opener = opener or urllib.request.urlopen
        self._sleep = sleep
        self.timeout_s = timeout_s
        self.request_delay_s = request_delay_s

    def get_json(self, path: str) -> Any:
        url = API_ROOT + path
        for attempt in range(4):
            request = urllib.request.Request(
                url, headers={"Accept": "application/json", "User-Agent": USER_AGENT}
            )
            try:
                response = self._opener(request, timeout=self.timeout_s)
                with response:
                    payload = response.read()
                    status = getattr(response, "status", 200)
                self._sleep(self.request_delay_s)
                if status >= 400:
                    raise RuntimeError(f"F1Archive HTTP {status} for {path}")
                return json.loads(payload.decode("utf-8"))
            except urllib.error.HTTPError as exc:
                if exc.code not in (429, 500, 502, 503, 504) or attempt == 3:
                    raise RuntimeError(f"F1Archive HTTP {exc.code} for {path}") from exc
                retry_after = exc.headers.get("Retry-After")
                delay = float(retry_after) if retry_after else min(2 ** attempt, 15)
                self._sleep(delay)
            except (TimeoutError, urllib.error.URLError):
                if attempt == 3:
                    raise
                self._sleep(min(2 ** attempt, 15))
        raise RuntimeError(f"F1Archive request failed after retries: {path}")


def _session_path(spec: SessionSpec) -> str:
    return f"/sessions/{spec.year}/{spec.event}/{spec.session}"


def _rows(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        return [row for row in payload if isinstance(row, dict)]
    if isinstance(payload, dict):
        for key in ("rows", "data", "items"):
            if isinstance(payload.get(key), list):
                return [row for row in payload[key] if isinstance(row, dict)]
    raise ValueError("Unexpected F1Archive tabular response shape")


def _is_dry_lap(lap: dict[str, Any], weather: list[dict[str, Any]]) -> bool:
    start, end = lap.get("start_ns"), lap.get("end_ns")
    if not isinstance(start, (int, float)) or not isinstance(end, (int, float)) or end <= start:
        return False
    window = [w for w in weather
              if isinstance(w.get("ts_ns"), (int, float))
              and start - 30_000_000_000 <= w["ts_ns"] <= end + 30_000_000_000]
    if not window:
        return False
    nearest_start = min(abs(w["ts_ns"] - start) for w in weather
                        if isinstance(w.get("ts_ns"), (int, float)))
    nearest_end = min(abs(w["ts_ns"] - end) for w in weather
                      if isinstance(w.get("ts_ns"), (int, float)))
    if nearest_start > 90_000_000_000 or nearest_end > 90_000_000_000:
        return False
    # null is unknown, not a dry-weather observation.
    return all(w.get("rainfall") is False or w.get("rainfall") == 0 for w in window)


def select_six_clean_laps(laps: list[dict[str, Any]],
                          weather: list[dict[str, Any]],
                          max_candidates: int = 6) -> list[dict[str, Any]]:
    candidates = []
    for lap in laps:
        if lap.get("deleted") is True or lap.get("pit_in_ns") is not None or lap.get("pit_out_ns") is not None:
            continue
        required = ("driver", "lap", "lap_time_ns", "s1_ns", "s2_ns", "s3_ns")
        if any(lap.get(key) is None for key in required):
            continue
        if any(not isinstance(lap[key], (int, float)) or lap[key] <= 0
               for key in ("lap_time_ns", "s1_ns", "s2_ns", "s3_ns")):
            continue
        if not _is_dry_lap(lap, weather):
            continue
        candidates.append(lap)
    candidates.sort(key=lambda row: row["lap_time_ns"])
    selected, drivers = [], set()
    for lap in candidates:
        driver = str(lap["driver"])
        if driver in drivers:
            continue
        selected.append(lap)
        drivers.add(driver)
        if len(selected) == max_candidates:
            return selected
    if len(selected) >= 6:
        return selected
    raise ValueError(f"Only {len(selected)} distinct drivers have a valid dry qualifying lap; six required")


def _position_points(samples: Any) -> np.ndarray:
    if not isinstance(samples, dict):
        raise ValueError("Lap telemetry has no samples object")
    xs, ys = samples.get("x"), samples.get("y")
    if not isinstance(xs, list) or not isinstance(ys, list) or len(xs) != len(ys):
        raise ValueError("Lap telemetry x/y channels are missing or misaligned")
    points = [(float(x), float(y)) for x, y in zip(xs, ys)
              if x is not None and y is not None]
    if len(points) < 100:
        raise ValueError(f"Only {len(points)} valid GPS samples in lap; at least 100 required")
    arr = np.asarray(points, dtype=float) * COORDINATE_SCALE_TO_METERS
    if not np.isfinite(arr).all():
        raise ValueError("Non-finite GPS coordinates in lap")
    return arr


def _load_tumftm_candidate(circuit: str) -> tuple[np.ndarray, float, int]:
    data_path = Path(__file__).resolve().parents[1] / "V393" / "track_data" / "tumftm_centerlines_v393.json"
    payload = json.loads(data_path.read_text(encoding="utf-8"))
    row = payload.get("circuits", {}).get(circuit)
    if not isinstance(row, dict):
        raise ValueError(f"No pinned TUMFTM candidate geometry for {circuit}")
    points = row.get("points")
    if not isinstance(points, list) or len(points) < 100:
        raise ValueError(f"Insufficient TUMFTM points for {circuit}")
    # V393 rows: [distance_m, x_m, y_m, width_right_m, width_left_m].
    centreline = np.asarray([[float(p[1]), float(p[2])] for p in points], dtype=float)
    if not np.isfinite(centreline).all():
        raise ValueError(f"Non-finite TUMFTM geometry for {circuit}")
    if any(len(p) != 5 or float(p[3]) <= 0 or float(p[4]) <= 0 for p in points):
        raise ValueError(f"Missing/invalid TUMFTM width profile for {circuit}")
    return centreline, float(row["circuit_length_m"]), len(points)


def audit_session(client: F1ArchiveClient, spec: SessionSpec) -> dict[str, Any]:
    base = _session_path(spec)
    session = client.get_json(base)
    availability = client.get_json(base + "/availability")
    if not isinstance(availability, dict):
        raise ValueError(f"{spec.circuit}: malformed feed availability")
    laps = _rows(client.get_json(base + "/laps"))
    weather = _rows(client.get_json(base + "/weather"))
    candidates = select_six_clean_laps(laps, weather, max_candidates=10)
    candidate_centreline, candidate_length_m, candidate_point_count = _load_tumftm_candidate(spec.circuit)

    lap_metrics, candidate_metrics, excluded_laps = [], [], []
    reference_points = None
    reference_lap = None
    for lap in candidates:
        driver, lap_no = str(lap["driver"]), int(lap["lap"])
        payload = client.get_json(f"{base}/laps/{urllib.parse.quote(driver)}/{lap_no}/telemetry")
        samples = payload.get("samples") if isinstance(payload, dict) else None
        points = _position_points(samples)
        source_metrics = rigid_icp_alignment(points, candidate_centreline)
        source_pass = (
            source_metrics["alignment_rmse_m"] < MAX_RMSE_M
            and source_metrics["centerline_coverage_pct"] >= MIN_COVERAGE_PCT
            and source_metrics["direction_consistency_pct"] >= MIN_DIRECTION_PCT
        )
        if not source_pass:
            excluded_laps.append({
                "driver": driver, "lap": lap_no,
                "reason": "candidate_geometry_gate_failed",
                "alignment_rmse_m": source_metrics["alignment_rmse_m"],
                "centerline_coverage_pct": source_metrics["centerline_coverage_pct"],
                "direction_consistency_pct": source_metrics["direction_consistency_pct"],
            })
            continue
        if reference_points is None:
            reference_points = points
            reference_lap = {"driver": driver, "lap": lap_no}
            metrics = {"alignment_rmse_m": 0.0, "centerline_coverage_pct": 100.0,
                       "direction_consistency_pct": 100.0, "median_distance_m": 0.0,
                       "p95_distance_m": 0.0}
        else:
            metrics = rigid_icp_alignment(points, reference_points)
        candidate_metrics.append(source_metrics)
        lap_metrics.append({
            "driver": driver, "lap": lap_no, "sample_count": len(points),
            "lap_time_ns": int(lap["lap_time_ns"]), **metrics,
            "tumftm_alignment_rmse_m": source_metrics["alignment_rmse_m"],
            "tumftm_centerline_coverage_pct": source_metrics["centerline_coverage_pct"],
            "tumftm_direction_consistency_pct": source_metrics["direction_consistency_pct"],
        })
        if len(lap_metrics) == 6:
            break
    if len(lap_metrics) < 6:
        raise ValueError(f"{spec.circuit}: only {len(lap_metrics)} distinct dry laps passed the pinned TUMFTM geometry gate")
    controls = lap_metrics[1:]
    max_rmse = max(x["alignment_rmse_m"] for x in controls)
    min_coverage = min(x["centerline_coverage_pct"] for x in controls)
    min_direction = min(x["direction_consistency_pct"] for x in controls)
    passed = (max_rmse < MAX_RMSE_M and min_coverage >= MIN_COVERAGE_PCT
              and min_direction >= MIN_DIRECTION_PCT)
    candidate_max_rmse = max(x["alignment_rmse_m"] for x in candidate_metrics)
    candidate_min_coverage = min(x["centerline_coverage_pct"] for x in candidate_metrics)
    candidate_min_direction = min(x["direction_consistency_pct"] for x in candidate_metrics)
    candidate_length_error = 100.0 * (path_length(reference_points) - candidate_length_m) / candidate_length_m
    if (candidate_max_rmse >= MAX_RMSE_M or candidate_min_coverage < MIN_COVERAGE_PCT
            or candidate_min_direction < MIN_DIRECTION_PCT or abs(candidate_length_error) > 2.0):
        candidate_status = "reject"
    elif abs(candidate_length_error) > 1.0:
        candidate_status = "conditional_layout_check"
    else:
        candidate_status = "pass"
    session_key = session.get("key") or session.get("session_key") if isinstance(session, dict) else None
    return {
        "circuit": spec.circuit, "session": f"{spec.year}/{spec.event}/{spec.session}",
        "session_key": session_key, "source_url": spec.source_url,
        "reference_lap": reference_lap, "reference_sample_count": len(reference_points),
        "reference_path_length_m": round(path_length(reference_points), 3),
        "selected_laps": lap_metrics, "excluded_laps": excluded_laps,
        "candidates_examined": len(lap_metrics) + len(excluded_laps),
        "max_inter_lap_rmse_m_excluding_reference": round(max_rmse, 3),
        "min_centerline_coverage_pct_excluding_reference": round(min_coverage, 3),
        "min_direction_consistency_pct_excluding_reference": round(min_direction, 3),
        "inter_lap_alignment_status": "pass" if passed else "reject",
        "tumftm_candidate": {
            "source": "TUMFTM/racetrack-database",
            "source_commit": "e59595d1f3573b30d1ded6a08984935b957688e0",
            "point_count": candidate_point_count, "track_width_profile_present": True,
            "source_length_m": round(candidate_length_m, 3),
            "gps_reference_length_delta_pct": round(candidate_length_error, 3),
            "max_alignment_rmse_m": round(candidate_max_rmse, 3),
            "min_centerline_coverage_pct": round(candidate_min_coverage, 3),
            "min_direction_consistency_pct": round(candidate_min_direction, 3),
            "geometry_status": candidate_status,
        },
        "production_status": "research_only_width_source_and_duel_validation_required",
        "raw_telemetry_written": False, "feed_availability": availability,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--circuits", nargs="+", choices=[s.circuit for s in SESSIONS],
                        default=[s.circuit for s in SESSIONS])
    parser.add_argument("--output", type=Path, required=True,
                        help="Metrics-only JSON output. Never use a repository path for raw data.")
    args = parser.parse_args()
    client = F1ArchiveClient()
    results = []
    for spec in SESSIONS:
        if spec.circuit in args.circuits:
            results.append(audit_session(client, spec))
            time.sleep(1.0)
    payload = {
        "version": "V399",
        "source": "F1Archive public read-only API",
        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
        "method": {
            "selection": "six fastest distinct-driver laps; valid lap and sectors; not deleted; not pit-in/out; dry weather checked around full lap",
            "alignment": "V182 rigid 2D ICP, 8 initial rotations, 25 iterations, 85% trimmed fit; full-point metrics",
            "coordinate_scale_to_meters": COORDINATE_SCALE_TO_METERS,
            "thresholds": {"max_rmse_m_exclusive": MAX_RMSE_M,
                           "min_coverage_pct": MIN_COVERAGE_PCT,
                           "min_direction_pct": MIN_DIRECTION_PCT},
            "raw_telemetry_persisted": False,
        },
        "circuits": results,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
                           encoding="utf-8")
    public_summary = [{
        "circuit": row["circuit"],
        "session": row["session"],
        "reference_lap": row["reference_lap"],
        "reference_sample_count": row["reference_sample_count"],
        "reference_path_length_m": row["reference_path_length_m"],
        "tumftm_candidate": row["tumftm_candidate"],
        "max_inter_lap_rmse_m_excluding_reference": row["max_inter_lap_rmse_m_excluding_reference"],
        "min_centerline_coverage_pct_excluding_reference": row["min_centerline_coverage_pct_excluding_reference"],
        "min_direction_consistency_pct_excluding_reference": row["min_direction_consistency_pct_excluding_reference"],
        "inter_lap_alignment_status": row["inter_lap_alignment_status"],
        "candidates_examined": row["candidates_examined"],
        "selected_laps": row["selected_laps"],
        "excluded_laps": row["excluded_laps"],
    } for row in results]
    print(json.dumps(public_summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
