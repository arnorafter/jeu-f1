"""V319 — apply frozen driver pace and V316 affinity to a prepared grid.

Chronometric pace is folded into base_lap_time_s. Circuit affinity is attached
to circuit_affinity_delta_s_per_lap so V91 retains its validated three-equal-
thirds application. Both effects are applied exactly once.
"""
from __future__ import annotations
from dataclasses import replace
from math import isfinite
from typing import Any, Sequence
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V318.driver_chronometry_frozen_v318 import calculate_driver_gp_delta_v318

VERSION="V319"

def apply_frozen_driver_chronometry_to_grid_v319(cars:Sequence[Any],gp:str):
    if gp not in OFFICIAL_GPS: raise ValueError(f"V319 unknown official GP: {gp!r}")
    if not isinstance(cars,(tuple,list)) or len(cars)!=18:
        raise ValueError("V319 requires exactly 18 prepared race cars")
    output=[]; seen=set(); applied=[]
    for car in cars:
        profile=getattr(car,"profile",None)
        driver=getattr(profile,"driver",None)
        if not isinstance(driver,str) or not driver or driver in seen:
            raise ValueError("V319 requires 18 unique named official drivers")
        seen.add(driver)
        base=getattr(car,"base_lap_time_s",None)
        if isinstance(base,bool) or not isinstance(base,(int,float)) or not isfinite(base):
            raise ValueError(f"V319 invalid base lap time for {driver}")
        calc=calculate_driver_gp_delta_v318(driver,gp)
        chrono_delta=calc["chrono_delta_s_per_lap"]
        affinity_gain=-calc["affinity_delta_s_per_lap"]
        output.append(replace(
            car, base_lap_time_s=float(base)+chrono_delta,
            circuit_affinity_delta_s_per_lap=affinity_gain,
        ))
        applied.append({"driver":driver,"gp":gp,"base_lap_time_s":float(base),
                        "chrono_delta_s_per_lap":chrono_delta,
                        "affinity_gain_s_per_lap":affinity_gain,
                        "adjusted_base_lap_time_s":float(base)+chrono_delta,
                        "calibration_version":"V318","affinity_version":"V316"})
    if len(seen)!=18: raise ValueError("V319 did not cover all 18 unique drivers")
    return tuple(output),{"version":VERSION,"calibration_version":"V318",
        "affinity_version":"V316","gp":gp,"driver_count":18,
        "chronometry_applied_once_to_base_lap_time":True,
        "affinity_applied_once_by_v91_three_equal_lap_thirds":True,
        "reflexes_excluded":True,"drivers":applied}

__all__=["VERSION","apply_frozen_driver_chronometry_to_grid_v319"]
