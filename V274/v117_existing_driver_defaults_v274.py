"""V274 — reuse existing V91 driver defaults at the new-game API boundary.

Only absent crew_skill and pace_variation_s fields are filled. Explicit values
are preserved byte-for-byte; invalid explicit values remain for V117 to reject.
No sporting rating, physical parameter, coefficient or historical module changes.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any

V91_DRIVER_DEFAULTS = {
    "crew_skill": 70,
    "pace_variation_s": 0.0,
}


def apply_v91_existing_driver_defaults_v274(payload: Any) -> Any:
    """Return a copied V117 payload with only the already-existing V91 defaults."""
    if not isinstance(payload, dict):
        return payload
    drivers = payload.get("drivers")
    if not isinstance(drivers, list):
        return payload

    normalized = deepcopy(payload)
    for driver in normalized["drivers"]:
        if not isinstance(driver, dict):
            continue
        for field, value in V91_DRIVER_DEFAULTS.items():
            if field not in driver:
                driver[field] = value
    return normalized


__all__ = ["V91_DRIVER_DEFAULTS", "apply_v91_existing_driver_defaults_v274"]
