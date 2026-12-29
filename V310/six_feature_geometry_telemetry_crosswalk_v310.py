"""V310 — six-feature geometry/telemetry crosswalk for the 18-GP calendar.

Geometry values are copied without transformation from V174's versioned CSV.
They remain candidate proxies; empirical telemetry remains a separate source.
No pilot seconds or coefficients are calculated.
"""
from __future__ import annotations

from V307.circuit_empirical_demand_v307 import CIRCUIT_DEMAND_V307

FEATURE_FIELDS = (
    "braking_performance_strong_m", "braking_mastery_medium_m",
    "fast_corner_m", "slow_corner_m", "acceleration_out_corner_m",
    "acceleration_relaunch_m",
)

# V174/six_feature_geometry_v174.csv — metres and assigned share, exact source rows.
GEOMETRY_ROWS_V310 = (
    ("Abu Dhabi", 5292.7, 5281, (1981.487,667.720,1206.580,494.856,400.718,182.922),93.22718083397886),
    ("Mexico",4297.2,4304,(2126.159,379.821,555.064,621.358,29.918,289.719),93.13124825467746),
    ("Canada",4357.5,4361,(965.543,399.692,1025.652,561.786,629.930,354.992),90.3633734939759),
    ("Brazil",4304.6,4309,(364.784,1463.863,759.575,617.183,349.544,174.953),86.64877108209822),
    ("Australia",5298.7,5278,(925.190,850.255,1209.806,623.044,245.051,795.316),87.73146243418196),
    ("Silverstone",5886.8,5891,(289.923,2365.062,1034.923,712.726,25.031,509.753),83.87261330434193),
    ("Monza",5790.2,5793,(1479.959,1838.988,1104.471,392.200,64.837,559.867),93.95737625643329),
    ("Imola",4898.2,4909,(1547.138,505.267,878.623,203.542,869.279,15.785),82.06428892246132),
    ("Espagne",4649.8,4655,(1499.532,599.930,505.456,786.112,239.711,859.319),96.56363714568369),
    ("Autriche",4315.4,4318,(429.450,1094.038,884.752,468.922,244.572,549.478),85.07125643045835),
    ("Hockenheim",4569.2,4574,(1151.044,1075.403,935.491,667.059,74.972,480.298),95.95257375470541),
    ("Nürburgring",5144.1,5148,(174.838,1260.490,1005.453,958.111,460.182,770.090),89.98969693435197),
    ("Zandvoort",4255.4,4259,(1032.055,257.911,1387.655,563.033,262.126,323.730),89.92033651360624),
    ("Japon",5802.9,5807,(435.238,1804.905,1364.806,608.226,249.892,279.840),81.73365041617122),
    ("Belgique",7000.1,7004,(499.998,1959.054,1624.762,737.671,160.035,589.489),79.58542020828274),
    ("Bahreïn",5405.7,5412,(1759.949,1564.611,504.849,606.866,779.804,149.771),99.26189022698263),
    ("États-Unis",5507.5,5514,(1245.481,2275.507,545.317,816.349,160.031,314.905),97.27740354062642),
    ("Chine",5445.2,5451,(1704.960,1509.005,355.385,831.802,239.735,754.441),99.08319253654597),
)


def build_six_feature_crosswalk_v310() -> tuple[dict, ...]:
    telemetry = {row["gp"]: row for row in CIRCUIT_DEMAND_V307}
    geometry = {row[0]: row for row in GEOMETRY_ROWS_V310}
    if set(geometry) != set(telemetry) or len(geometry) != 18:
        raise ValueError("V310 geometry/telemetry mapping must cover the exact 18-GP calendar")
    rows = []
    for gp, g in geometry.items():
        t = telemetry[gp]
        rows.append({
            "gp": gp,
            "geometry_candidate_status": "GEOMETRY_DERIVED_CANDIDATE_NOT_VALIDATED",
            "geometry_length_m": g[1],
            "reference_length_m": g[2],
            "feature_lengths_m": dict(zip(FEATURE_FIELDS, g[3])),
            "assigned_share_pct": g[4],
            "telemetry_kind": t["telemetry_kind"],
            "telemetry_valid_samples": t.get("valid_samples"),
            "brake_active_time_pct": t["brake_active_time_pct"],
            "brake_active_distance_pct": t["brake_active_distance_pct"],
            "full_throttle_time_pct": t["full_throttle_time_pct"],
            "full_throttle_distance_pct": t["full_throttle_distance_pct"],
            "telemetry_and_geometry_are_separate": True,
        })
    return tuple(rows)


SIX_FEATURE_CROSSWALK_V310 = build_six_feature_crosswalk_v310()


def validate_six_feature_crosswalk_v310() -> None:
    if len(SIX_FEATURE_CROSSWALK_V310) != 18:
        raise ValueError("V310 must contain exactly 18 GPs")
    if len({row["gp"] for row in SIX_FEATURE_CROSSWALK_V310}) != 18:
        raise ValueError("V310 contains duplicate GPs")
    for row in SIX_FEATURE_CROSSWALK_V310:
        if set(row["feature_lengths_m"]) != set(FEATURE_FIELDS):
            raise ValueError(f"{row['gp']}: incomplete six-feature geometry")
        if any(value < 0 for value in row["feature_lengths_m"].values()):
            raise ValueError(f"{row['gp']}: negative geometry candidate volume")
        if row["geometry_candidate_status"] != "GEOMETRY_DERIVED_CANDIDATE_NOT_VALIDATED":
            raise ValueError(f"{row['gp']}: geometry candidate status was changed")
        if not row["telemetry_and_geometry_are_separate"]:
            raise ValueError(f"{row['gp']}: source separation invariant failed")
        if row["telemetry_kind"] == "geometry_only":
            for field in ("telemetry_valid_samples", "brake_active_time_pct",
                          "brake_active_distance_pct", "full_throttle_time_pct",
                          "full_throttle_distance_pct"):
                if row[field] is not None:
                    raise ValueError(f"{row['gp']}: geometry-only telemetry was imputed")
        if row["telemetry_kind"] == "aggregate":
            if row["brake_active_distance_pct"] is not None or row["full_throttle_distance_pct"] is not None:
                raise ValueError(f"{row['gp']}: aggregate distance telemetry was imputed")


validate_six_feature_crosswalk_v310()
