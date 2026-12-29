"""V307 — empirical circuit-demand inventory, separate from driver gains.

Source: Calibration_empirique_F1_donnees_reelles_v2.xlsx
tabs "Télémétrie 16 circuits" and "Géométrie couverture 18".
Raw telemetry: 13 circuits; aggregated telemetry: 3; geometry-only: 2.
Missing values remain None. Geometry estimates are not telemetry measurements.
No value in this module is a causal seconds-per-driver-point coefficient.
"""
from __future__ import annotations

CIRCUIT_DEMAND_V307 = [
    {
        "gp": "Abu Dhabi",
        "valid_samples": 101241,
        "average_speed_kmh": 170.0709001293942,
        "estimated_brake_active_seconds_per_lap": 13.44732081222035,
        "length_m": 5292.7,
        "telemetry_kind": "raw",
        "brake_active_time_pct": 16.13674301913257,
        "brake_active_distance_pct": 14.25472831172088,
        "full_throttle_time_pct": 30.675319287452,
        "full_throttle_distance_pct": 44.73024437169855,
        "geometry_braking_pct": 48.9013169081943,
        "geometry_traction_pct": 41.79341356963365
    },
    {
        "gp": "Mexico",
        "valid_samples": 101411,
        "average_speed_kmh": 154.6375048071708,
        "estimated_brake_active_seconds_per_lap": 16.72492249213596,
        "length_m": 4297.2,
        "telemetry_kind": "raw",
        "brake_active_time_pct": 21.72052341461972,
        "brake_active_distance_pct": 19.67157594146127,
        "full_throttle_time_pct": 22.65138890258453,
        "full_throttle_distance_pct": 36.87822711385287,
        "geometry_braking_pct": 48.08712650097738,
        "geometry_traction_pct": 43.66098855068417
    },
    {
        "gp": "Canada",
        "valid_samples": 129336,
        "average_speed_kmh": 174.4792555823591,
        "estimated_brake_active_seconds_per_lap": 15.20034106513267,
        "length_m": 4357.5,
        "telemetry_kind": "raw",
        "brake_active_time_pct": 20.90678542710459,
        "brake_active_distance_pct": 18.41293428941707,
        "full_throttle_time_pct": 37.28737551803056,
        "full_throttle_distance_pct": 52.25030934483237,
        "geometry_braking_pct": 38.61388410786001,
        "geometry_traction_pct": 33.11072862880092
    },
    {
        "gp": "Brazil",
        "valid_samples": 155487,
        "average_speed_kmh": 145.6122312476284,
        "estimated_brake_active_seconds_per_lap": 19.52716385807173,
        "length_m": 4304.6,
        "telemetry_kind": "raw",
        "brake_active_time_pct": 22.3928688572035,
        "brake_active_distance_pct": 21.07316941967502,
        "full_throttle_time_pct": 16.26759793423244,
        "full_throttle_distance_pct": 28.99640637412751,
        "geometry_braking_pct": 45.9090275519212,
        "geometry_traction_pct": 40.3335966175719
    },
    {
        "gp": "Australia",
        "valid_samples": 108108,
        "average_speed_kmh": 196.2056832056832,
        "estimated_brake_active_seconds_per_lap": 12.17421022727273,
        "length_m": 5298.7,
        "telemetry_kind": "raw",
        "brake_active_time_pct": 15.81289081289081,
        "brake_active_distance_pct": 13.43543725677153,
        "full_throttle_time_pct": 40.7962407962408,
        "full_throttle_distance_pct": 53.62470708974944,
        "geometry_braking_pct": 45.45077094381642,
        "geometry_traction_pct": 38.74723988902938
    },
    {
        "gp": "Silverstone",
        "valid_samples": 151493,
        "average_speed_kmh": 190.3,
        "estimated_brake_active_seconds_per_lap": 14.85033305,
        "length_m": 5886.8,
        "telemetry_kind": "aggregate",
        "brake_active_time_pct": 16.7,
        "brake_active_distance_pct": None,
        "full_throttle_time_pct": 37.2,
        "full_throttle_distance_pct": None,
        "geometry_braking_pct": 47.52157369029014,
        "geometry_traction_pct": 42.25385608479989
    },
    {
        "gp": "Monza",
        "valid_samples": 103257,
        "average_speed_kmh": 195.3172472568446,
        "estimated_brake_active_seconds_per_lap": 12.76052589751784,
        "length_m": 5790.2,
        "telemetry_kind": "raw",
        "brake_active_time_pct": 15.89432193459039,
        "brake_active_distance_pct": 13.56503700047259,
        "full_throttle_time_pct": 31.18432648633991,
        "full_throttle_distance_pct": 44.04072065828423,
        "geometry_braking_pct": 28.79175158025629,
        "geometry_traction_pct": 24.12524610548859
    },
    {
        "gp": "Imola",
        "valid_samples": 102499,
        "average_speed_kmh": 173.5309222529,
        "estimated_brake_active_seconds_per_lap": 13.85313141396501,
        "length_m": 4898.2,
        "telemetry_kind": "raw",
        "brake_active_time_pct": 18.27920272392901,
        "brake_active_distance_pct": 17.10801249340108,
        "full_throttle_time_pct": 28.85003756134206,
        "full_throttle_distance_pct": 40.75495948583439,
        "geometry_braking_pct": 50.36135723326937,
        "geometry_traction_pct": 41.15389326691437
    },
    {
        "gp": "Espagne",
        "valid_samples": 90067,
        "average_speed_kmh": 169.2649583088146,
        "estimated_brake_active_seconds_per_lap": 11.60452203914864,
        "length_m": 4649.8,
        "telemetry_kind": "raw",
        "brake_active_time_pct": 16.06026624623891,
        "brake_active_distance_pct": 14.79000783142109,
        "full_throttle_time_pct": 27.47954300687266,
        "full_throttle_distance_pct": 40.12519190371836,
        "geometry_braking_pct": 56.46694481483075,
        "geometry_traction_pct": 50.33764893113683
    },
    {
        "gp": "Autriche",
        "valid_samples": 98924,
        "average_speed_kmh": 176.9710990255145,
        "estimated_brake_active_seconds_per_lap": 11.28521548410901,
        "length_m": 4315.4,
        "telemetry_kind": "raw",
        "brake_active_time_pct": 17.28902996239538,
        "brake_active_distance_pct": 15.94382515887359,
        "full_throttle_time_pct": 30.00485220977721,
        "full_throttle_distance_pct": 42.63917773567197,
        "geometry_braking_pct": 39.45868285674561,
        "geometry_traction_pct": 33.20202067015804
    },
    {
        "gp": "Hockenheim",
        "length_m": 4569.2,
        "telemetry_kind": "geometry_only",
        "brake_active_time_pct": None,
        "brake_active_distance_pct": None,
        "full_throttle_time_pct": None,
        "full_throttle_distance_pct": None,
        "geometry_braking_pct": 51.27812308500395,
        "geometry_traction_pct": 45.02538737634598
    },
    {
        "gp": "Nürburgring",
        "length_m": 5144.1,
        "telemetry_kind": "geometry_only",
        "brake_active_time_pct": None,
        "brake_active_distance_pct": None,
        "full_throttle_time_pct": None,
        "full_throttle_distance_pct": None,
        "geometry_braking_pct": 51.87301957582473,
        "geometry_traction_pct": 46.03915164946249
    },
    {
        "gp": "Zandvoort",
        "valid_samples": 95905,
        "average_speed_kmh": 164.7401908138262,
        "estimated_brake_active_seconds_per_lap": 12.96917564256295,
        "length_m": 4255.4,
        "telemetry_kind": "raw",
        "brake_active_time_pct": 18.2764193733382,
        "brake_active_distance_pct": 17.33694030234127,
        "full_throttle_time_pct": 27.53766748344716,
        "full_throttle_distance_pct": 40.39514994633117,
        "geometry_braking_pct": 63.4816938478169,
        "geometry_traction_pct": 52.36405508295343
    },
    {
        "gp": "Japon",
        "valid_samples": 91217,
        "average_speed_kmh": 181.8530756328316,
        "estimated_brake_active_seconds_per_lap": 12.77646248506309,
        "length_m": 5802.9,
        "telemetry_kind": "raw",
        "brake_active_time_pct": 14.30983259699398,
        "brake_active_distance_pct": 12.31676037834324,
        "full_throttle_time_pct": 30.31452470482476,
        "full_throttle_distance_pct": 41.81227631576004,
        "geometry_braking_pct": 48.21554739871444,
        "geometry_traction_pct": 43.47309104068655
    },
    {
        "gp": "Belgique",
        "valid_samples": 174530,
        "average_speed_kmh": 186.5,
        "estimated_brake_active_seconds_per_lap": 20.3383797,
        "length_m": 7000.1,
        "telemetry_kind": "aggregate",
        "brake_active_time_pct": 17.7,
        "brake_active_distance_pct": None,
        "full_throttle_time_pct": 34.3,
        "full_throttle_distance_pct": None,
        "geometry_braking_pct": 36.66804759932,
        "geometry_traction_pct": 32.31382408822731
    },
    {
        "gp": "Bahreïn",
        "valid_samples": 114837,
        "average_speed_kmh": 169.4,
        "estimated_brake_active_seconds_per_lap": 17.644116,
        "length_m": 5405.7,
        "telemetry_kind": "aggregate",
        "brake_active_time_pct": 19.6,
        "brake_active_distance_pct": None,
        "full_throttle_time_pct": 32.4,
        "full_throttle_distance_pct": None,
        "geometry_braking_pct": 40.3481510257691,
        "geometry_traction_pct": 34.42847364818618
    },
    {
        "gp": "États-Unis",
        "valid_samples": 121156,
        "average_speed_kmh": 161.953390669369,
        "estimated_brake_active_seconds_per_lap": 16.64232491168411,
        "length_m": 5507.5,
        "telemetry_kind": "raw",
        "brake_active_time_pct": 17.82577833536928,
        "brake_active_distance_pct": 15.67533754977043,
        "full_throttle_time_pct": 24.55594440225824,
        "full_throttle_distance_pct": 36.96049283885593,
        "geometry_braking_pct": 58.22787108488426,
        "geometry_traction_pct": 51.6005447117567
    },
    {
        "gp": "Chine",
        "valid_samples": 120471,
        "average_speed_kmh": 161.1419179719601,
        "estimated_brake_active_seconds_per_lap": 16.50558419827178,
        "length_m": 5445.2,
        "telemetry_kind": "raw",
        "brake_active_time_pct": 17.40418855990238,
        "brake_active_distance_pct": 15.64596219129597,
        "full_throttle_time_pct": 25.62691436113255,
        "full_throttle_distance_pct": 39.58960059188259,
        "geometry_braking_pct": 43.36296187467861,
        "geometry_traction_pct": 38.86174979798722
    }
]

EXPECTED_CIRCUITS_V307 = (
    "Abu Dhabi", "Mexico", "Canada", "Brazil", "Australia", "Silverstone",
    "Monza", "Imola", "Espagne", "Autriche", "Hockenheim", "Nürburgring",
    "Zandvoort", "Japon", "Belgique", "Bahreïn", "États-Unis", "Chine",
)


def validate_circuit_demand_v307() -> None:
    if tuple(row["gp"] for row in CIRCUIT_DEMAND_V307) != EXPECTED_CIRCUITS_V307:
        raise ValueError("V307 circuit inventory does not match the official 18-GP calendar")
    kinds = [row["telemetry_kind"] for row in CIRCUIT_DEMAND_V307]
    if kinds.count("raw") != 13 or kinds.count("aggregate") != 3 or kinds.count("geometry_only") != 2:
        raise ValueError("V307 source coverage must remain 13 raw + 3 aggregate + 2 geometry-only")
    for row in CIRCUIT_DEMAND_V307:
        if row["length_m"] <= 0:
            raise ValueError(f"Invalid circuit length: {row['gp']}")
        for key in ("brake_active_time_pct", "brake_active_distance_pct",
                    "full_throttle_time_pct", "full_throttle_distance_pct",
                    "geometry_braking_pct", "geometry_traction_pct"):
            value = row[key]
            if value is not None and not 0 <= value <= 100:
                raise ValueError(f"Invalid percentage {key} for {row['gp']}")
        if row["telemetry_kind"] == "geometry_only" and any(
            row[key] is not None for key in (
                "brake_active_time_pct", "brake_active_distance_pct",
                "full_throttle_time_pct", "full_throttle_distance_pct"
            )
        ):
            raise ValueError(f"Geometry-only circuit contains invented telemetry: {row['gp']}")
        if row["telemetry_kind"] == "aggregate" and any(
            row[key] is not None for key in (
                "brake_active_distance_pct", "full_throttle_distance_pct"
            )
        ):
            raise ValueError(f"Aggregate circuit contains unavailable distance telemetry: {row['gp']}")


validate_circuit_demand_v307()
