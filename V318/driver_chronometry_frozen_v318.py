"""V318 — frozen 18-driver chronometry calibration, approved 31/12/2026."""
from __future__ import annotations
import copy, json
from pathlib import Path
from typing import Any
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V304.driver_chronometric_v2_v304 import CHRONO_TRAITS, DRIVER_SCORES_V2, NEUTRAL_SCORE

VERSION = "V318"
STATUS = "user_approved_frozen"
ROOT = Path(__file__).resolve().parents[1]
EXPOSURE_PATH = ROOT / "V310" / "18_circuit_exposure_matrix_v310.json"
AFFINITY_PATH = ROOT / "V316" / "pilot_circuit_affinity_v316.json"
COEFFICIENTS_V318 = {"FP":0.002183002,"FM":0.001785753,"VR":0.000183587,"VL":0.000320431,"AP":0.002147212,"AM":0.002380015}
AP_EXPOSURE_FIELD = "slow_corner_exit_opportunities_per_lap"
AFFINITY_SECONDS_PER_CODE = 0.15
FROZEN_SEASON_SPREAD_REFERENCE_S_PER_GP = 0.2181604909166667
DRIVER_SCORES_V318 = copy.deepcopy(DRIVER_SCORES_V2)
DRIVER_SCORES_V318["Lewis Hamilton"] = {"FP":78,"FM":78,"VR":78,"VL":70,"AP":71,"AM":83,"R":67}
DRIVER_SCORES_V318["Kimi Antonelli"] = {"FP":70,"FM":70,"VR":75,"VL":70,"AP":82,"AM":83,"R":75}

def load_v318_sources():
    exposure=json.loads(EXPOSURE_PATH.read_text(encoding="utf-8"))
    affinity=json.loads(AFFINITY_PATH.read_text(encoding="utf-8"))
    if exposure.get("version")!="V310" or exposure.get("covered_circuit_count")!=18:
        raise ValueError("V318 requires complete V310 exposure matrix")
    if [r.get("official_gp") for r in exposure.get("circuits",[])]!=list(OFFICIAL_GPS):
        raise ValueError("V318 V310 circuit order differs from official calendar")
    if affinity.get("version")!="V316" or affinity.get("circuits")!=list(OFFICIAL_GPS):
        raise ValueError("V318 requires exact V316 affinity matrix")
    if set(affinity.get("drivers",{}))!=set(DRIVER_SCORES_V318):
        raise ValueError("V318 affinity matrix must cover exactly 18 drivers")
    return exposure,affinity

def audit_frozen_calibration_v318():
    if tuple(COEFFICIENTS_V318)!=CHRONO_TRAITS or abs(sum(COEFFICIENTS_V318.values())-0.009)>1e-12:
        raise ValueError("V318 coefficients/order/sum invalid")
    if len(DRIVER_SCORES_V318)!=18: raise ValueError("V318 requires 18 drivers")
    for driver,scores in DRIVER_SCORES_V318.items():
        if set(scores)!={*CHRONO_TRAITS,"R"} or any(type(v)is not int or not 60<=v<=100 for v in scores.values()) or sum(scores.values())!=525:
            raise ValueError(f"V318 invalid seven-note profile: {driver}")
    exposure,affinity=load_v318_sources()
    return {"version":VERSION,"status":STATUS,"driver_count":18,"gp_count":18,"driver_gp_rows":324,
            "neutral_score":NEUTRAL_SCORE,"coefficients":dict(COEFFICIENTS_V318),
            "coefficient_sum":sum(COEFFICIENTS_V318.values()),"driver_points_each":525,
            "driver_points_total":9450,"ap_proxy":AP_EXPOSURE_FIELD,
            "affinity_rule":"V318 time delta = +0.15 * V316 affinity code; V316 gain = -time delta",
            "affinity_rows":sum(len(v) for v in affinity["drivers"].values()),
            "spread_reference_s_per_gp":FROZEN_SEASON_SPREAD_REFERENCE_S_PER_GP,
            "historical_0_199_s_per_gp_reproduced":False,"production_calibration_frozen":True}

def calculate_driver_gp_delta_v318(driver:str,gp:str)->dict[str,Any]:
    audit_frozen_calibration_v318()
    if driver not in DRIVER_SCORES_V318: raise ValueError(f"V318 unknown driver: {driver!r}")
    if gp not in OFFICIAL_GPS: raise ValueError(f"V318 unknown GP: {gp!r}")
    exposure,affinity=load_v318_sources()
    circuit=next(r for r in exposure["circuits"] if r["official_gp"]==gp)
    scores=DRIVER_SCORES_V318[driver]; features=circuit["features"]; contributions={}
    for trait in CHRONO_TRAITS:
        count=circuit[AP_EXPOSURE_FIELD] if trait=="AP" else features[trait]["events_per_lap"]
        contributions[trait]=(NEUTRAL_SCORE-scores[trait])*COEFFICIENTS_V318[trait]*float(count)
    code=affinity["drivers"][driver][OFFICIAL_GPS.index(gp)]
    if type(code)is not int or code not in (-2,-1,0,1,2): raise ValueError("V318 invalid affinity code")
    chrono=sum(contributions.values()); aff_delta=AFFINITY_SECONDS_PER_CODE*code
    return {"version":VERSION,"status":STATUS,"driver":driver,"gp":gp,
            "trait_contributions_s_per_lap":contributions,"chrono_delta_s_per_lap":chrono,
            "affinity_code":code,"affinity_delta_s_per_lap":aff_delta,
            "total_driver_delta_s_per_lap":chrono+aff_delta,
            "ap_exposure_source":AP_EXPOSURE_FIELD,"reflexes_used_in_chronometry":False}

def build_frozen_18x18_matrix_v318():
    audit_frozen_calibration_v318()
    rows=[calculate_driver_gp_delta_v318(d,gp) for d in DRIVER_SCORES_V318 for gp in OFFICIAL_GPS]
    totals=[{"driver":d,"season_cumulative_delta_s":sum(r["total_driver_delta_s_per_lap"] for r in rows if r["driver"]==d)} for d in DRIVER_SCORES_V318]
    totals.sort(key=lambda r:r["season_cumulative_delta_s"])
    spread=totals[-1]["season_cumulative_delta_s"]-totals[0]["season_cumulative_delta_s"]
    return {"version":VERSION,"status":STATUS,"rows":rows,"driver_gp_row_count":len(rows),
            "season_totals":totals,"cumulative_spread_s":spread,"spread_s_per_gp":spread/18,
            "frozen_reference_s_per_gp":FROZEN_SEASON_SPREAD_REFERENCE_S_PER_GP,
            "note":"0.2176 s/GP is the frozen V313/V317 analytical reference; exact recalculation is reported from V310/V316."}

__all__=["VERSION","STATUS","COEFFICIENTS_V318","DRIVER_SCORES_V318","audit_frozen_calibration_v318","calculate_driver_gp_delta_v318","build_frozen_18x18_matrix_v318"]
