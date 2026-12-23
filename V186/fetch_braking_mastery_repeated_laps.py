from __future__ import annotations
import csv, json, math, statistics, time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
import requests

BASE = "https://api.openf1.org/v1"
SESSIONS = {"Bahrain": 9468, "Silverstone": 9554, "Spa": 9570}
MAX_LAPS = 5
MIN_LAPS = 3

def get_json(endpoint, params):
    for attempt in range(7):
        r = requests.get(f"{BASE}/{endpoint}", params=params, timeout=180)
        if r.status_code == 429 or r.status_code >= 500:
            wait = float(r.headers.get("Retry-After", 0) or 0)
            time.sleep(max(wait, 2 * (attempt + 1)))
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError(f"OpenF1 retries exhausted: {endpoint} {params}")

def parse_dt(value):
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))

def select_laps(rows):
    valid = [r for r in rows if r.get("lap_duration") and r.get("date_start")
             and not r.get("is_pit_out_lap") and float(r["lap_duration"]) > 0]
    if not valid:
        return []
    # Exclude obvious outliers/traffic by retaining laps within 5% of the fastest
    # representative pace, while keeping a minimum three-lap sample when possible.
    durations = [float(r["lap_duration"]) for r in valid]
    fastest = min(durations)
    pace = [r for r in valid if float(r["lap_duration"]) <= fastest * 1.05]
    if len(pace) < MIN_LAPS:
        median = statistics.median(durations)
        pace = sorted(valid, key=lambda r: abs(float(r["lap_duration"]) - median))[:MIN_LAPS]
    pace = sorted(pace, key=lambda r: float(r["lap_duration"]))[:MAX_LAPS]
    return sorted(pace, key=lambda r: int(r.get("lap_number") or 0))

def brake_events(samples):
    samples = sorted(samples, key=lambda x: x.get("date", ""))
    events, active = [], []
    for s in samples:
        b = float(s.get("brake") or 0)
        if b >= 50:
            active.append(s)
        elif active:
            if len(active) >= 2:
                events.append(active)
            active = []
    if len(active) >= 2:
        events.append(active)
    return events

def summarize_lap(lap, samples):
    events = brake_events(samples)
    speeds, durations, ramps = [], [], []
    for ev in events:
        try:
            t0, t1 = parse_dt(ev[0]["date"]), parse_dt(ev[-1]["date"])
            v = [float(x["speed"]) for x in ev if x.get("speed") is not None]
            if not v or t0 is None or t1 is None:
                continue
            speeds.append(v[0])
            durations.append(max(0.0, (t1-t0).total_seconds()))
            # Binary brake signal: characterize event duration and speed at onset,
            # not pressure modulation or derivative/jerk.
        except (ValueError, TypeError, KeyError):
            continue
    return {
        "lap_number": lap.get("lap_number"),
        "lap_duration_s": float(lap["lap_duration"]),
        "sample_count": len(samples),
        "brake_event_count": len(speeds),
        "brake_onset_speeds_kmh": speeds,
        "brake_event_durations_s": durations,
        "median_brake_onset_speed_kmh": statistics.median(speeds) if speeds else None,
        "median_brake_event_duration_s": statistics.median(durations) if durations else None,
    }

def main():
    out = Path("V186/braking_mastery_repeated_laps")
    out.mkdir(parents=True, exist_ok=True)
    raw, driver_summaries, coverage = {}, [], []
    for circuit, session in SESSIONS.items():
        laps = get_json("laps", {"session_key": session})
        by_driver = defaultdict(list)
        for lap in laps:
            by_driver[str(lap.get("driver_number"))].append(lap)
        circuit_data = {"session_key": session, "drivers": {}}
        for driver, all_laps in sorted(by_driver.items(), key=lambda x: int(x[0])):
            chosen = select_laps(all_laps)
            if not chosen:
                continue
            telemetry = get_json("car_data", {"session_key": session, "driver_number": int(driver)})
            raw_key = f"{circuit}_{driver}"
            raw[raw_key] = {"selected_laps": chosen, "car_data": telemetry}
            per_lap = []
            for lap in chosen:
                start = parse_dt(lap["date_start"])
                end = start.timestamp() + float(lap["lap_duration"])
                samples = [s for s in telemetry if s.get("date") and
                           start.timestamp() <= parse_dt(s["date"]).timestamp() <= end]
                per_lap.append(summarize_lap(lap, samples))
            eligible = [x for x in per_lap if x["brake_event_count"] >= 4]
            counts = [x["brake_event_count"] for x in eligible]
            onset_medians = [x["median_brake_onset_speed_kmh"] for x in eligible if x["median_brake_onset_speed_kmh"] is not None]
            duration_medians = [x["median_brake_event_duration_s"] for x in eligible if x["median_brake_event_duration_s"] is not None]
            count_cv = (statistics.pstdev(counts) / statistics.mean(counts)) if len(counts) >= 2 and statistics.mean(counts) else None
            row = {
                "circuit": circuit, "session_key": session, "driver_number": int(driver),
                "available_clean_laps": len([r for r in all_laps if r.get("lap_duration") and r.get("date_start") and not r.get("is_pit_out_lap")]),
                "selected_laps": len(chosen), "analyzable_laps": len(eligible),
                "lap_results": per_lap, "brake_event_count_cv": count_cv,
                "median_onset_speed_across_laps_kmh": statistics.median(onset_medians) if onset_medians else None,
                "median_event_duration_across_laps_s": statistics.median(duration_medians) if duration_medians else None,
                "repeatability_status": "insufficient" if len(eligible) < 3 else "exploratory_only",
            }
            circuit_data["drivers"][driver] = row
            driver_summaries.append(row)
            coverage.append({"circuit": circuit, "driver": int(driver), "selected_laps": len(chosen),
                             "analyzable_laps": len(eligible), "events": sum(counts)})
        print(circuit, "drivers", len(circuit_data["drivers"]), flush=True)
        raw[circuit] = circuit_data
    (out / "repeated_lap_braking_raw.json").write_text(json.dumps(raw, indent=2))
    (out / "repeated_lap_braking_analysis.json").write_text(json.dumps({"coverage": coverage, "drivers": driver_summaries,
        "method": "within-driver repeated laps; binary brake-event onset speed and event duration; no pressure modulation, jerk, lap-time coefficient or driver score",
        "selection": "up to five non-pit-out timed laps within 5% of fastest lap; minimum three closest-to-median fallback",
        "warning": "Exploratory telemetry analysis only. Does not isolate driver control from tyres, fuel, traffic, setup or track evolution."}, indent=2))
    with (out / "repeated_lap_braking_summary.csv").open("w", newline="") as f:
        fields = ["circuit","driver_number","available_clean_laps","selected_laps","analyzable_laps","brake_event_count_cv","median_onset_speed_across_laps_kmh","median_event_duration_across_laps_s","repeatability_status"]
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for r in driver_summaries: w.writerow({k:r.get(k) for k in fields})
    report = ["# V186 — Analyse exploratoire des freinages répétés", "",
      "## Méthode", "Comparaison intra-pilote sur plusieurs tours propres, en conservant la chronologie complète des échantillons. Le canal brake est traité comme binaire : détection des événements, vitesse au début et durée de l'événement. Aucun jerk ni score de pression n'est calculé.", "",
      "## Limites", "Les écarts entre tours restent influencés par les pneus, le carburant, le trafic, les réglages et l'évolution de piste. Les vitesses OpenF1 sont quantifiées. Cette analyse ne peut donc pas, seule, produire une note de maîtrise validée ni un effet chronométrique.", "",
      "## Couverture"]
    for c in SESSIONS:
        rows = [x for x in coverage if x["circuit"] == c]
        report.append(f"- {c} : {len(rows)} pilotes ; {sum(x['selected_laps'] for x in rows)} tours retenus ; {sum(x['analyzable_laps'] for x in rows)} tours avec au moins quatre événements détectés.")
    report += ["", "## Décision", "Aucune note pilote et aucun coefficient chronométrique ne sont produits. La méthode sera jugée sur la stabilité des mesures entre tours et circuits, pas sur la seule réussite technique de l'extraction."]
    (out / "REPEATED_LAP_BRAKING_ANALYSIS.md").write_text("\n".join(report) + "\n")
    print("ANALYSIS EXTRACTION COMPLETE", len(driver_summaries), "driver-circuit samples", flush=True)

if __name__ == "__main__":
    main()
