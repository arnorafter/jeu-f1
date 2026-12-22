"""V169 — audited force-source contract for V40/V41 and V86.

The archived V40/V41 kernels contain lap-level penalties and health indicators,
not torque, power, tyre friction, normal load or brake force. This module
therefore refuses to infer forces from those fields. It defines a dimensional
adapter for future explicit wheel-torque and tyre-load evidence only.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import isfinite
from typing import Any

class ForceSourceUnavailableV169(ValueError):
    """Raised when a requested force cannot be supported by V40/V41 outputs."""

@dataclass(frozen=True)
class SourceCapabilityV169:
    quantity: str
    available_in_v40_v41_v86: bool
    source: str
    unit: str
    interpretation: str

SOURCE_CAPABILITIES_V169 = (
    SourceCapabilityV169("fuel_mass", True, "V86 PhysicsLedgerV86.fuel_before_kg/fuel_after_kg", "kg", "Usable for inertial mass when dry vehicle mass is supplied."),
    SourceCapabilityV169("tyre_wear", True, "V40 LapResult.wear_before/wear_after", "ratio", "Condition indicator only; not a friction coefficient."),
    SourceCapabilityV169("tyre_temperature", True, "V40 LapResult.tyre_temp_before_c/after_c", "degC", "Thermal state only; no temperature-to-friction law is defined."),
    SourceCapabilityV169("tyre_compound", True, "V86 PhysicsLedgerV86.compound", "category", "Compound identity only; no force capacity per compound."),
    SourceCapabilityV169("tyre_time_loss", True, "V40 LapResult.total_physics_delta_s", "s/lap", "Lap-time penalty; not a force or acceleration."),
    SourceCapabilityV169("engine_component_health", True, "V41 EngineLapResult.component_health", "%", "Reliability state; not torque or power."),
    SourceCapabilityV169("engine_risk_index", True, "V41 EngineLapResult.risk_index", "index 0-100", "Diagnostic index, explicitly not failure probability or output power."),
    SourceCapabilityV169("circuit_traction_demand", True, "V40 CircuitProfile.traction_index", "dimensionless index", "Demand descriptor; not available grip or tyre force."),
    SourceCapabilityV169("circuit_braking_demand", True, "V40 CircuitProfile.braking_index", "dimensionless index", "Demand descriptor; not brake capacity."),
    SourceCapabilityV169("wheel_torque", False, "Absent from V40/V41/V86", "N.m", "Required to derive drive force at the contact patch."),
    SourceCapabilityV169("engine_power", False, "Absent from V40/V41/V86", "W", "Could derive force only with wheel power and nonzero speed."),
    SourceCapabilityV169("tyre_friction_coefficient", False, "Absent from V40/V41/V86", "dimensionless", "Required with normal load to bound longitudinal tyre force."),
    SourceCapabilityV169("normal_load", False, "Absent from V40/V41/V86", "N", "Required to calculate friction-limited force."),
    SourceCapabilityV169("brake_force", False, "Absent from V40/V41/V86", "N", "No brake torque, hydraulic pressure or calibrated deceleration-to-force source."),
    SourceCapabilityV169("dry_vehicle_mass", False, "Absent from V40/V41/V86", "kg", "Required in addition to fuel mass for total inertial mass."),
    SourceCapabilityV169("aerodynamic_drag_area", False, "Absent from V40/V41/V86", "m2", "Required for speed-dependent aerodynamic drag."),
)

def source_capability_v169(quantity: str) -> SourceCapabilityV169:
    for item in SOURCE_CAPABILITIES_V169:
        if item.quantity == quantity:
            return item
    raise KeyError(f"Unknown physical quantity: {quantity}")

def require_v40_v41_force_source_v169(quantity: str) -> None:
    item = source_capability_v169(quantity)
    if not item.available_in_v40_v41_v86:
        raise ForceSourceUnavailableV169(
            f"{quantity} is not present in V40/V41/V86 source outputs ({item.unit}); "
            "no conversion from lap-time delta, wear or health index is permitted."
        )

@dataclass(frozen=True)
class WheelForceEvidenceV169:
    car_id: str
    timestamp_s: float
    wheel_torque_nm: float
    effective_wheel_radius_m: float
    tyre_friction_coefficient: float
    normal_load_n: float
    provenance: str
    source_reference: str

@dataclass(frozen=True)
class WheelForceResolutionV169:
    car_id: str
    timestamp_s: float
    torque_derived_drive_force_n: float
    tyre_longitudinal_force_limit_n: float
    available_drive_force_n: float
    provenance: str
    eligible_for_race_physics: bool

def resolve_wheel_force_v169(evidence: WheelForceEvidenceV169) -> WheelForceResolutionV169:
    """Resolve drive force only from explicitly supplied, unit-labelled evidence.

    F_wheel = T_wheel / r_eff
    F_tyre,max = mu * F_normal
    F_available = min(F_wheel, F_tyre,max)

    This does not claim that V40/V41 provide any of these inputs. Test fixtures
    are accepted for QA but marked ineligible for race physics.
    """
    if not evidence.car_id or not evidence.source_reference:
        raise ValueError("V169 force evidence requires car ID and source reference")
    values=(evidence.timestamp_s,evidence.wheel_torque_nm,evidence.effective_wheel_radius_m,
            evidence.tyre_friction_coefficient,evidence.normal_load_n)
    if not all(isfinite(x) for x in values):
        raise ValueError("V169 force evidence must contain finite values")
    if evidence.timestamp_s < 0 or evidence.wheel_torque_nm < 0 or evidence.effective_wheel_radius_m <= 0:
        raise ValueError("Invalid timestamp, wheel torque or effective wheel radius")
    if evidence.tyre_friction_coefficient < 0 or evidence.normal_load_n < 0:
        raise ValueError("Tyre friction coefficient and normal load must be non-negative")
    if evidence.provenance not in {"REAL_SYNCHRONIZED_TELEMETRY","CALIBRATED_MODEL","TEST_FIXTURE"}:
        raise ValueError("Unrecognized V169 force evidence provenance")
    drive=evidence.wheel_torque_nm/evidence.effective_wheel_radius_m
    tyre_limit=evidence.tyre_friction_coefficient*evidence.normal_load_n
    return WheelForceResolutionV169(
        evidence.car_id,evidence.timestamp_s,round(drive,6),round(tyre_limit,6),
        round(min(drive,tyre_limit),6),evidence.provenance,
        evidence.provenance in {"REAL_SYNCHRONIZED_TELEMETRY","CALIBRATED_MODEL"}
    )

def audit_v86_ledger_fields_v169(record: Any) -> dict[str, bool]:
    """Report the physical source fields actually exposed by one V86 ledger row."""
    fields=("fuel_before_kg","fuel_after_kg","compound","tyre_wear_before","tyre_wear_after",
            "tyre_temperature_after_c","tyre_physics_delta_s","engine_health",
            "weighted_engine_health","engine_risk_index")
    return {name: hasattr(record,name) for name in fields}

__all__=["ForceSourceUnavailableV169","SourceCapabilityV169","SOURCE_CAPABILITIES_V169",
"source_capability_v169","require_v40_v41_force_source_v169","WheelForceEvidenceV169",
"WheelForceResolutionV169","resolve_wheel_force_v169","audit_v86_ledger_fields_v169"]
