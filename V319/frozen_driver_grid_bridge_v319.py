"""V319 — apply the frozen V318 driver delta to a prepared 18-car grid."""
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
        delta=calc["total_driver_delta_s_per_lap"]
        output.append(replace(car,base_lap_time_s=float(base)+delta))
        applied.append({"driver":driver,"gp":gp,"base_lap_time_s":float(base),
                        "driver_delta_s_per_lap":delta,
                        "adjusted_base_lap_time_s":float(base)+delta,
                        "calibration_version":"V318"})
    if len(seen)!=18: raise ValueError("V319 did not cover all 18 unique drivers")
    return tuple(output),{"version":VERSION,"calibration_version":"V318",
        "gp":gp,"driver_count":18,"applied_once_to_base_lap_time":True,
        "affinity_included":True,"reflexes_excluded":True,"drivers":applied}

__all__=["VERSION","apply_frozen_driver_chronometry_to_grid_v319"]
