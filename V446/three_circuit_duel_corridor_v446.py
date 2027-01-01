"""V446 — unified three-circuit duel corridor integration.

Loads the existing circuit-specific geometry without changing its evidence
quality. Provisional widths remain usable for controlled gameplay/QA only;
production certification is fail-closed until station-local surveyed edges exist.
"""
from __future__ import annotations

from dataclasses import dataclass

from V393.track_frame_duel_geometry_v393 import TrackGeometryV393
from V440.imola_gameplay_circuit_v440 import load_imola_gameplay_circuit_v440
from V442.abu_dhabi_gameplay_circuit_v442 import load_abu_dhabi_gameplay_circuit_v442
from V444.zandvoort_provisional_corridor_v444 import load_zandvoort_provisional_corridor_v444

SUPPORTED_CIRCUITS_V446 = ("Abu Dhabi", "Imola", "Zandvoort")


@dataclass(frozen=True)
class DuelCircuitCorridorV446:
    circuit_name: str
    geometry: TrackGeometryV393
    quality_status: str
    production_track_limits_certified: bool
    source_version: str

    @property
    def gameplay_corridor_locked(self) -> bool:
        """True when the selected uniform corridor is a frozen game rule.

        This flag is deliberately independent from FIA/production certification.
        """
        return self.quality_status.startswith("gameplay_locked_")

    @property
    def gameplay_usable(self) -> bool:
        return bool(self.geometry.points) and all(
            p.width_left_m is not None and p.width_right_m is not None
            for p in self.geometry.points
        )


def load_duel_circuit_corridor_v446(
    circuit_name: str, *, require_production_certified: bool = False
) -> DuelCircuitCorridorV446:
    """Single entry point for locked gameplay widths; never upgrades evidence."""
    if circuit_name == "Abu Dhabi":
        profile = load_abu_dhabi_gameplay_circuit_v442()
        result = DuelCircuitCorridorV446(
            circuit_name, profile.track_geometry, profile.quality_status,
            False, "V442",
        )
    elif circuit_name == "Imola":
        profile = load_imola_gameplay_circuit_v440()
        result = DuelCircuitCorridorV446(
            circuit_name, profile.track_geometry.geometry, profile.quality_status,
            False, "V440/V394",
        )
    elif circuit_name == "Zandvoort":
        profile = load_zandvoort_provisional_corridor_v444()
        result = DuelCircuitCorridorV446(
            circuit_name, profile.geometry, profile.quality_status,
            profile.production_track_limits_certified, "V444/V415/V406",
        )
    else:
        raise ValueError(f"V446 unsupported duel circuit: {circuit_name}")

    if not result.gameplay_usable:
        raise ValueError(f"V446 {circuit_name} has incomplete corridor widths")
    if require_production_certified and not result.production_track_limits_certified:
        raise ValueError(
            f"V446 refuses production use for {circuit_name}: "
            f"{result.quality_status}; station-local surveyed track edges are required"
        )
    return result


__all__ = [
    "DuelCircuitCorridorV446", "SUPPORTED_CIRCUITS_V446",
    "load_duel_circuit_corridor_v446",
]
