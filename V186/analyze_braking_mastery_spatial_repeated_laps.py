from __future__ import annotations
import csv, json, math, statistics, time
from collections import defaultdict
from datetime import datetime
from pathlib import Path
import requests

BASE = "https://api.openf1.org/v1"
SESSIONS = {"Bahrain": 9468, "Silverstone": 9554, "Spa": 9570}
MAX_LAPS, MIN_LAPS = 5, 3
MAX_GPS_DELTA_S = 0.75
CLUSTER_PROGRESS = 0.018

def get_json(endpoint, params):
    for attempt in range(8):
        r = requests.get(f"{BASE}/{endpoint}", params=params, timeout=240)
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(max(float(r.headers.get("Retry-After", 0) or 0), 3 * (attempt + 1)))
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError(f"OpenF1 retries exhausted: {endpoint} {params}")

def ts(v):
    return datetime.fromisoformat(v.replace("Z", "+00:00")).timestamp()

def select_laps(rows):
    valid = [r for r in rows if r.get("lap_duration") and r.get("date_start") and not r.get("is_pit_out_lap") and float(r["lap_duration"]) > 0]
    if not valid: return []
    fastest = min(float(r["lap_duration"]) for r in valid)
    selected = [r for r in valid if float(r["lap_duration"]) <= fastest * 1.05]
    if len(selected) < MIN_LAPS:
        med = statistics.median(float(r["lap_duration"]) for r in valid)
        selected = sorted(valid, key=lambda r: abs(float(r["lap_duration"]) - med))[:MIN_LAPS]
    return sorted(sorted(selected, key=lambda r: float(r["lap_duration"]))[:MAX_LAPS], key=lambda r: int(r.get("lap_number") or 0))

def events(samples):
    out, active = [], []
    for s in sorted(samples, key=lambda x: x["t"]):
        if float(s.get("brake") or 0) >= 50: active.append(s)
        elif active:
            if len(active) >= 2: out.append(active)
            active = []
    if len(active) >= 2: out.append(active)
    return out

def gps_track(points, start, end):
    rows = []
    for p in points:
        try:
            t = ts(p["date"])
            if start <= t <= end and p.get("x") is not None and p.get("y") is not None: rows.append((t, float(p["x"]), float(p["y"])))
        except (KeyError, ValueError, TypeError): continue
    rows.sort()
    if len(rows) < 10: return []
    clean = []
    segment = 0
    for row in rows:
        if clean and row[0] <= clean[-1][0]:
            continue
        if clean:
            dt = row[0] - clean[-1][0]
            if dt > 2.0:
                # Start a new GPS segment after a telemetry gap. Do not discard
                # every later point, and do not bridge the missing spatial interval.
                segment += 1
        clean.append((*row, segment))
    if len(clean) < 10: return []
    dist, total = [], 0.0
    for i, row in enumerate(clean):
        if i and row[3] == clean[i-1][3]:
            total += math.hypot(row[1]-clean[i-1][1], row[2]-clean[i-1][2])
        dist.append((row[0], total))
    if total <= 0: return []
    return [(t, d/total) for t, d in dist]

def nearest_progress(track, t):
    if not track: return None
    best = min(track, key=lambda p: abs(p[0]-t))
    return best[1] if abs(best[0]-t) <= MAX_GPS_DELTA_S else None

def cluster_events(items):
    # A braking zone may contribute at most one observation per lap.
    # Otherwise two threshold-crossing fragments from one lap can falsely
    # satisfy the minimum-repeat requirement.
    items = sorted(items, key=lambda x: (x["progress"], x["lap_number"]))
    clusters = []
    for item in items:
        target = next((
            c for c in clusters
            if all(x["lap_number"] != item["lap_number"] for x in c)
            and abs(statistics.median(x["progress"] for x in c)-item["progress"]) <= CLUSTER_PROGRESS
        ), None)
        if target is None:
            clusters.append([item])
        else:
            target.append(item)
    return sorted(clusters, key=lambda c: statistics.median(x["progress"] for x in c))

def cv(values):
    if len(values) < 2 or statistics.mean(values) == 0: return None
    return statistics.pstdev(values) / statistics.mean(values) * 100

def main():
    out = Path("V186/braking_mastery_spatial_repeated_laps")
    out.mkdir(parents=True, exist_ok=True)
    results, circuit_meta = [], {}
    for circuit, session in SESSIONS.items():
        laps = get_json("laps", {"session_key": session})
        by_driver = defaultdict(list)
        for lap in laps: by_driver[str(lap.get("driver_number"))].append(lap)
        circuit_count, gps_records_total = 0, 0
        for driver, all_laps in sorted(by_driver.items(), key=lambda x: int(x[0])):
            chosen = select_laps(all_laps)
            if len(chosen) < MIN_LAPS: continue
            driver_no = int(driver)
            # OpenF1 location endpoint requires driver_number; session-wide query returns HTTP 422.
            gps = get_json("location", {"session_key": session, "driver_number": driver_no})
            gps_records_total += len(gps)
            car = get_json("car_data", {"session_key": session, "driver_number": driver_no})
            driver_events, usable_laps = [], 0
            diagnostic_done = False
            for lap in chosen:
                start = ts(lap["date_start"]); end = start + float(lap["lap_duration"])
                lap_car = []
                for s in car:
                    try:
                        t = ts(s["date"])
                        if start <= t <= end: lap_car.append({**s, "t": t})
                    except (KeyError, ValueError, TypeError): pass
                track = gps_track(gps, start, end)
                if not diagnostic_done:
                    raw_in_window = []
                    for p in gps:
                        try:
                            pt = ts(p["date"])
                            if start <= pt <= end and p.get("x") is not None and p.get("y") is not None:
                                raw_in_window.append((pt, float(p["x"]), float(p["y"])))
                        except (KeyError, ValueError, TypeError):
                            pass
                    print("GPS_DIAG", circuit, driver_no, "lap", lap.get("lap_number"),
                          "lap_start_end", round(start,3), round(end,3),
                          "gps_total", len(gps), "gps_window", len(raw_in_window),
                          "gps_track", len(track),
                          "gps_first", gps[0] if gps else None,
                          "gps_window_first_last", (raw_in_window[0], raw_in_window[-1]) if raw_in_window else None,
                          flush=True)
                    diagnostic_done = True
                if len(track) < 10: continue
                usable_laps += 1
                for ev in events(lap_car):
                    t0, t1 = ev[0]["t"], ev[-1]["t"]
                    progress = nearest_progress(track, t0)
                    if progress is None: continue
                    speeds = [float(x["speed"]) for x in ev if x.get("speed") is not None]
                    if speeds:
                        # Preserve the raw in-event telemetry profile for a separate
                        # mastery-quality audit. The binary brake channel cannot by
                        # itself grade finesse; throttle overlap and speed evolution
                        # are retained as observations, not converted into a score.
                        profile = []
                        for sample in ev:
                            sample_progress = nearest_progress(track, sample["t"])
                            profile.append({
                                "elapsed_s": round(sample["t"] - t0, 3),
                                "progress_pct": round(sample_progress * 100, 4) if sample_progress is not None else None,
                                "speed_kmh": float(sample["speed"]) if sample.get("speed") is not None else None,
                                "throttle_pct": float(sample["throttle"]) if sample.get("throttle") is not None else None,
                                "brake": float(sample.get("brake") or 0),
                                "n_gear": int(sample["n_gear"]) if sample.get("n_gear") is not None else None,
                            })
                        throttle_values = [p["throttle_pct"] for p in profile if p["throttle_pct"] is not None]
                        overlap_pct = (sum(v > 5 for v in throttle_values) / len(throttle_values) * 100) if throttle_values else None
                        driver_events.append({
                            "lap_number": int(lap.get("lap_number") or 0),
                            "progress": progress,
                            "onset_speed_kmh": speeds[0],
                            "duration_s": max(0.0, t1-t0),
                            "gps_coverage_points": len(track),
                            "brake_throttle_overlap_pct": round(overlap_pct, 2) if overlap_pct is not None else None,
                            "profile": profile,
                        })
            valid_clusters = []
            for idx, cluster in enumerate(cluster_events(driver_events), 1):
                lap_ids = sorted(set(x["lap_number"] for x in cluster))
                if len(lap_ids) < 3: continue
                a, d = cv([x["onset_speed_kmh"] for x in cluster]), cv([x["duration_s"] for x in cluster])
                lap_event_counts = {lap: sum(1 for x in cluster if x["lap_number"] == lap) for lap in lap_ids}
                valid_clusters.append({"zone": idx, "progress_pct": round(statistics.median(x["progress"] for x in cluster)*100, 2), "laps_observed": len(lap_ids), "event_count": len(cluster), "duplicate_lap_events": sum(n - 1 for n in lap_event_counts.values()), "max_events_same_lap": max(lap_event_counts.values()), "lap_numbers": lap_ids, "onset_speed_cv_pct": round(a, 2) if a is not None else None, "duration_cv_pct": round(d, 2) if d is not None else None, "median_onset_speed_kmh": round(statistics.median(x["onset_speed_kmh"] for x in cluster), 1), "median_duration_s": round(statistics.median(x["duration_s"] for x in cluster), 3), "median_brake_throttle_overlap_pct": round(statistics.median([x["brake_throttle_overlap_pct"] for x in cluster if x["brake_throttle_overlap_pct"] is not None]), 2) if any(x["brake_throttle_overlap_pct"] is not None for x in cluster) else None, "events": [{"lap_number": x["lap_number"], "progress_pct": round(x["progress"]*100, 3), "onset_speed_kmh": x["onset_speed_kmh"], "duration_s": round(x["duration_s"], 3), "gps_coverage_points": x["gps_coverage_points"], "brake_throttle_overlap_pct": x["brake_throttle_overlap_pct"], "profile": x["profile"]} for x in sorted(cluster, key=lambda x: (x["lap_number"], x["progress"]))]})
            results.append({"circuit": circuit, "session_key": session, "driver_number": driver_no, "selected_laps": len(chosen), "gps_usable_laps": usable_laps, "mapped_braking_events": len(driver_events), "repeatable_zones_3plus_laps": len(valid_clusters), "duplicate_lap_events_in_zones": sum(z["duplicate_lap_events"] for z in valid_clusters), "zones": valid_clusters})
            circuit_count += 1
        circuit_meta[circuit] = {"session_key": session, "lap_records": len(laps), "drivers_with_data": circuit_count, "gps_records": gps_records_total}
        print(circuit, "drivers", circuit_count, "GPS records", gps_records_total, flush=True)
    summary = {"method": "GPS-mapped repeated-lap braking events; event onset matched to nearest in-lap GPS sample; no extrapolation; position expressed as cumulative GPS path fraction.", "thresholds": {"max_gps_time_difference_s": MAX_GPS_DELTA_S, "zone_cluster_tolerance_lap_fraction": CLUSTER_PROGRESS, "minimum_laps_per_zone": 3}, "circuits": circuit_meta, "driver_circuit_results": results, "decision": "Exploratory spatial repeatability only. No driver score, lap-time coefficient, or change to frozen parameters."}
    (out/"spatial_repeated_lap_braking.json").write_text(json.dumps(summary, indent=2))
    event_fields = ["circuit","driver_number","zone","lap_number","zone_progress_pct","event_progress_pct","onset_speed_kmh","duration_s","gps_coverage_points"]
    with (out/"spatial_braking_zone_events.csv").open("w", newline="") as f:
        w=csv.DictWriter(f, fieldnames=event_fields); w.writeheader()
        for r in results:
            for z in r["zones"]:
                for e in z["events"]:
                    w.writerow({"circuit":r["circuit"],"driver_number":r["driver_number"],"zone":z["zone"],"lap_number":e["lap_number"],"zone_progress_pct":z["progress_pct"],"event_progress_pct":e["progress_pct"],"onset_speed_kmh":e["onset_speed_kmh"],"duration_s":e["duration_s"],"gps_coverage_points":e["gps_coverage_points"]})
    fields = ["circuit","driver_number","selected_laps","gps_usable_laps","mapped_braking_events","repeatable_zones_3plus_laps","duplicate_lap_events_in_zones"]
    with (out/"spatial_repeated_lap_braking.csv").open("w", newline="") as f:
        w=csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for r in results: w.writerow({k:r.get(k) for k in fields})
    lines=["# V186 — Freinages répétés géolocalisés", "", "Comparaison des freinages par position GPS sur le tour. Chaque début d'événement est associé au point GPS temporellement le plus proche, uniquement si l'écart est inférieur ou égal à 0,75 s. Aucun point GPS n'est extrapolé.", "", "## Couverture"]
    for c,m in circuit_meta.items(): lines.append(f"- {c} : {m['drivers_with_data']} pilotes, {m['gps_records']} points GPS bruts.")
    lines += ["", "## Zones répétées", "Le rapport JSON et le CSV d'événements détaillent les observations par tour. Le nombre d'événements multiples provenant d'un même tour dans une zone est comptabilisé séparément ; ces doublons ne doivent pas être interprétés comme des tours indépendants."]
    for r in results: lines.append(f"- {r['circuit']} / pilote {r['driver_number']} : {r['gps_usable_laps']} tours GPS exploitables, {r['mapped_braking_events']} freinages géolocalisés, {r['repeatable_zones_3plus_laps']} zones retrouvées sur au moins 3 tours.")
    lines += ["", "## Limites et décision", "La position GPS permet de comparer des freinages situés au même endroit, mais les différences restent influencées par les pneus, le carburant, le trafic, les réglages et l'évolution de piste. La vitesse OpenF1 est quantifiée et le canal brake est binaire. Les résultats restent exploratoires : aucune note 60–100 ni aucun effet chronométrique ne sont calculés."]
    (out/"SPATIAL_REPEATED_LAP_BRAKING_AUDIT.md").write_text("\n".join(lines)+"\n")
    print("SPATIAL REPEATED-LAP ANALYSIS COMPLETE", len(results), "driver-circuit rows", flush=True)

if __name__ == "__main__": main()
