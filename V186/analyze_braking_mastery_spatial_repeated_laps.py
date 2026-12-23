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
    valid = [r for r in rows if r.get("lap_duration") and r.get("date_start")
             and not r.get("is_pit_out_lap") and float(r["lap_duration"]) > 0]
    if not valid: return []
    fastest = min(float(r["lap_duration"]) for r in valid)
    selected = [r for r in valid if float(r["lap_duration"]) <= fastest * 1.05]
    if len(selected) < MIN_LAPS:
        med = statistics.median(float(r["lap_duration"]) for r in valid)
        selected = sorted(valid, key=lambda r: abs(float(r["lap_duration"]) - med))[:MIN_LAPS]
    return sorted(sorted(selected, key=lambda r: float(r["lap_duration"]))[:MAX_LAPS],
                  key=lambda r: int(r.get("lap_number") or 0))

def events(samples):
    out, active = [], []
    for s in sorted(samples, key=lambda x: x["t"]):
        if float(s.get("brake") or 0) >= 50:
            active.append(s)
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
            if start <= t <= end and p.get("x") is not None and p.get("y") is not None:
                rows.append((t, float(p["x"]), float(p["y"])))
        except (KeyError, ValueError, TypeError):
            continue
    rows.sort()
    if len(rows) < 10: return []
    # Remove duplicate timestamps and implausible GPS jumps; preserve actual sample times.
    clean = []
    for row in rows:
        if clean and row[0] <= clean[-1][0]: continue
        if clean:
            dt = row[0] - clean[-1][0]
            step = math.hypot(row[1]-clean[-1][1], row[2]-clean[-1][2])
            if dt > 2.0 or step > 100: continue
        clean.append(row)
    if len(clean) < 10: return []
    dist, total = [], 0.0
    for i, row in enumerate(clean):
        if i:
            total += math.hypot(row[1]-clean[i-1][1], row[2]-clean[i-1][2])
        dist.append((row[0], total))
    if total < 1000: return []
    return [(t, d/total) for t, d in dist]

def nearest_progress(track, t):
    if not track: return None
    best = min(track, key=lambda p: abs(p[0]-t))
    if abs(best[0]-t) > MAX_GPS_DELTA_S: return None
    return best[1]

def cluster_events(items):
    # Cluster by normalized position around the lap, not by event order.
    items = sorted(items, key=lambda x: x["progress"])
    clusters = []
    for item in items:
        target = next((c for c in clusters if abs(statistics.median(x["progress"] for x in c)-item["progress"]) <= CLUSTER_PROGRESS), None)
        if target is None: clusters.append([item])
        else: target.append(item)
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
        gps = get_json("location", {"session_key": session})
        by_driver = defaultdict(list)
        for lap in laps: by_driver[str(lap.get("driver_number"))].append(lap)
        circuit_count = 0
        for driver, all_laps in sorted(by_driver.items(), key=lambda x: int(x[0])):
            chosen = select_laps(all_laps)
            if len(chosen) < MIN_LAPS: continue
            car = get_json("car_data", {"session_key": session, "driver_number": int(driver)})
            driver_events = []
            usable_laps = 0
            for lap in chosen:
                start = ts(lap["date_start"])
                end = start + float(lap["lap_duration"])
                lap_car = []
                for s in car:
                    try:
                        t = ts(s["date"])
                        if start <= t <= end: lap_car.append({**s, "t": t})
                    except (KeyError, ValueError, TypeError): pass
                track = gps_track([p for p in gps if str(p.get("driver_number")) == driver], start, end)
                if len(track) < 10: continue
                usable_laps += 1
                for ev in events(lap_car):
                    t0, t1 = ev[0]["t"], ev[-1]["t"]
                    progress = nearest_progress(track, t0)
                    if progress is None: continue
                    speeds = [float(x["speed"]) for x in ev if x.get("speed") is not None]
                    if not speeds: continue
                    driver_events.append({
                        "lap_number": int(lap.get("lap_number") or 0),
                        "progress": progress,
                        "onset_speed_kmh": speeds[0],
                        "duration_s": max(0.0, t1-t0),
                        "gps_coverage_points": len(track)
                    })
            clusters = cluster_events(driver_events)
            valid_clusters = []
            for idx, cluster in enumerate(clusters, 1):
                lap_ids = sorted(set(x["lap_number"] for x in cluster))
                if len(lap_ids) < 3: continue
                valid_clusters.append({
                    "zone": idx,
                    "progress_pct": round(statistics.median(x["progress"] for x in cluster)*100, 2),
                    "laps_observed": len(lap_ids),
                    "lap_numbers": lap_ids,
                    "onset_speed_cv_pct": round(cv([x["onset_speed_kmh"] for x in cluster]), 2) if cv([x["onset_speed_kmh"] for x in cluster]) is not None else None,
                    "duration_cv_pct": round(cv([x["duration_s"] for x in cluster]), 2) if cv([x["duration_s"] for x in cluster]) is not None else None,
                    "median_onset_speed_kmh": round(statistics.median(x["onset_speed_kmh"] for x in cluster), 1),
                    "median_duration_s": round(statistics.median(x["duration_s"] for x in cluster), 3)
                })
            row = {
                "circuit": circuit, "session_key": session, "driver_number": int(driver),
                "selected_laps": len(chosen), "gps_usable_laps": usable_laps,
                "mapped_braking_events": len(driver_events), "repeatable_zones_3plus_laps": len(valid_clusters),
                "zones": valid_clusters
            }
            results.append(row); circuit_count += 1
        circuit_meta[circuit] = {"session_key": session, "lap_records": len(laps), "drivers_with_data": circuit_count, "gps_records": len(gps)}
        print(circuit, "drivers", circuit_count, "GPS records", len(gps), flush=True)
    summary = {
        "method": "GPS-mapped repeated-lap braking events; each event onset matched to nearest in-lap GPS sample; no extrapolation; position expressed as cumulative GPS path fraction.",
        "thresholds": {"max_gps_time_difference_s": MAX_GPS_DELTA_S, "zone_cluster_tolerance_lap_fraction": CLUSTER_PROGRESS, "minimum_laps_per_zone": 3},
        "circuits": circuit_meta, "driver_circuit_results": results,
        "decision": "Exploratory spatial repeatability only. No driver score, lap-time coefficient, or change to frozen parameters."
    }
    (out/"spatial_repeated_lap_braking.json").write_text(json.dumps(summary, indent=2))
    fields = ["circuit","driver_number","selected_laps","gps_usable_laps","mapped_braking_events","repeatable_zones_3plus_laps"]
    with (out/"spatial_repeated_lap_braking.csv").open("w", newline="") as f:
        w=csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for r in results: w.writerow({k:r.get(k) for k in fields})
    lines=["# V186 — Freinages répétés géolocalisés", "",
      "Comparaison des freinages par position GPS sur le tour. Chaque début d'événement est associé au point GPS temporellement le plus proche, uniquement si l'écart est inférieur ou égal à 0,75 s. Aucun point GPS n'est extrapolé.",
      "", "## Couverture"]
    for c,m in circuit_meta.items():
        lines.append(f"- {c} : {m['drivers_with_data']} pilotes, {m['gps_records']} points GPS bruts.")
    lines += ["", "## Zones répétées"]
    for r in results:
        lines.append(f"- {r['circuit']} / pilote {r['driver_number']} : {r['gps_usable_laps']} tours GPS exploitables, {r['mapped_braking_events']} freinages géolocalisés, {r['repeatable_zones_3plus_laps']} zones retrouvées sur au moins 3 tours.")
    lines += ["", "## Limites et décision",
      "La position GPS permet de comparer des freinages situés au même endroit, mais les différences restent influencées par les pneus, le carburant, le trafic, les réglages et l'évolution de piste. La vitesse OpenF1 est quantifiée et le canal brake est binaire. Les résultats restent exploratoires : aucune note 60–100 ni aucun effet chronométrique ne sont calculés."]
    (out/"SPATIAL_REPEATED_LAP_BRAKING_AUDIT.md").write_text("\n".join(lines)+"\n")
    print("SPATIAL REPEATED-LAP ANALYSIS COMPLETE", len(results), "driver-circuit rows", flush=True)

if __name__ == "__main__": main()
