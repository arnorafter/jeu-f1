"""V315: forensic audit of the archived V183 replay pipeline.

This is a source-level audit. It does not replay telemetry or claim a numerical
root cause. It records observable operations and their validation implications.
"""
PIPELINE = (
    {"stage":"GPS ordering","operation":"sort GPS rows by timestamp","source":"feature_counts","risk":"duplicate or non-monotonic timestamps are not explicitly rejected"},
    {"stage":"GPS-to-centreline fit","operation":"8 initial rotations; iterative nearest-neighbour/Kabsch fit; retain nearest 85%","source":"align_and_project","risk":"local minima and parallel-track ambiguity; no recorded fit diagnostics beyond RMSE"},
    {"stage":"GPS distance projection","operation":"project onto one of up to 8 adjacent candidate segments from 4 nearest vertices","source":"align_and_project","risk":"nearest-vertex candidate set can omit the geometrically closest segment in dense/overlapping geometry"},
    {"stage":"GPS distance unwrapping","operation":"unwrap centreline phase, then enforce non-decreasing distance with maximum.accumulate","source":"align_and_project","risk":"backward projection noise becomes flat distance plateaus; sample-level correction is not measured"},
    {"stage":"car/GPS synchronization","operation":"linear interpolation of projected GPS distance at car_data timestamps using numpy.interp","source":"feature_counts","risk":"timestamps outside GPS coverage clamp to endpoint values; duplicate GPS timestamps are not explicitly handled"},
    {"stage":"acceleration smoothing","operation":"for each car interval, select nearest samples around midpoint +/-0.5s and fit a linear speed slope","source":"feature_counts","risk":"nearest-sample window is not a fixed resampling grid; overlapping windows reuse samples"},
    {"stage":"interval eligibility","operation":"require positive dt <=0.75s; smoothed window 0.75–1.25s; internal gap <=0.75s; centreline delta <= one quarter lap","source":"feature_counts","risk":"excluded interval distance is not separately itemized by exclusion reason"},
    {"stage":"distance allocation","operation":"split interval across centreline segments; weight measured-speed distance by projected segment-distance fraction","source":"feature_counts","risk":"weighting combines car-speed distance and projected centreline fractions; their disagreement is not reported"},
    {"stage":"feature priority","operation":"braking, then corner, then acceleration","source":"feature_counts","risk":"priority is explicit; strict and broad acceleration are evaluated independently"},
    {"stage":"lap selection","operation":"select exactly six driver location files per circuit by archive path","source":"audit","risk":"selection is path-based; no lap-quality, completeness, driver or session manifest is emitted"},
)
KNOWN_LIMITS = (
    "V178 replay generator is absent from the retained V178 source tree.",
    "V183 archived raw artifact is not currently available from the referenced Actions run.",
    "No same-input V178/V183 replay can be performed from retained sources.",
)

def build_pipeline_audit_v315():
    return {
        "version":"V315",
        "source_file":"V183/v183_event_definition_comparison.py",
        "stages":list(PIPELINE),
        "stage_count":len(PIPELINE),
        "confirmed_risk_points":[x["stage"] for x in PIPELINE],
        "known_limits":list(KNOWN_LIMITS),
        "root_cause_established":False,
        "replay_completed":False,
        "promotion_allowed":False,
        "pilot_scores_modified":False,
        "v4_coefficients_modified":False,
        "game_rules_modified":False,
    }

def validate_pipeline_audit_v315():
    result=build_pipeline_audit_v315()
    if result["stage_count"] != 10:
        raise ValueError("V315 must retain all ten inspected replay stages")
    names=[x["stage"] for x in result["stages"]]
    if len(names)!=len(set(names)):
        raise ValueError("Pipeline stage names must be unique")
    required={"GPS-to-centreline fit","GPS distance projection","GPS distance unwrapping","car/GPS synchronization","acceleration smoothing","interval eligibility","distance allocation","feature priority","lap selection"}
    if not required.issubset(set(names)):
        raise ValueError("A critical replay stage is missing")
    if result["root_cause_established"] or result["replay_completed"] or result["promotion_allowed"]:
        raise ValueError("Source audit cannot claim replay or establish a numerical root cause")
    if any(result[k] for k in ("pilot_scores_modified","v4_coefficients_modified","game_rules_modified")):
        raise ValueError("V315 must not alter game calibration")
    return {"version":result["version"],"stage_count":result["stage_count"],"root_cause_established":False,"replay_completed":False,"promotion_allowed":False}

__all__=["PIPELINE","build_pipeline_audit_v315","validate_pipeline_audit_v315"]
