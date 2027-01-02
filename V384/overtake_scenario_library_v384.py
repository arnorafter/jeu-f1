"""V384 — reusable authored library of representative overtake scenarios.

The library supplies only lateral target profiles and a phase schedule. It
does not invent longitudinal performance, racing rules, envelope radius, or
vehicle constants. Those remain explicit simulation inputs.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Tuple

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralTargetV377
from V381.overtake_phase_coordinator_v381 import (
    OvertakePhaseWindowV381, OvertakePlanV381,
)


@dataclass(frozen=True)
class OvertakeScenarioDefinitionV384:
    scenario_id: str
    label_fr: str
    description_fr: str
    attacker_offsets_m: Tuple[float, float, float, float, float]
    defender_offsets_m: Tuple[float, float, float, float, float]
    expected_longitudinal_pass: bool
    purpose: str


SCENARIOS_V384 = (
    OvertakeScenarioDefinitionV384(
        "inside_pass", "Dépassement par l'intérieur",
        "L'attaquant se décale vers l'intérieur, reste à côté puis revient sur la trajectoire.",
        (0.0, -2.0, -2.0, -1.0, 0.0), (0.0, 0.0, 0.0, 0.0, 0.0),
        True, "Tester une trajectoire d'attaque intérieure.",
    ),
    OvertakeScenarioDefinitionV384(
        "inside_pass_clearance", "Dépassement intérieur avec marge",
        "Variante de validation géométrique : l'attaquant conserve une marge latérale mesurable pendant le dépassement intérieur.",
        (0.0, -3.0, -3.0, -1.5, 0.0), (0.0, 0.0, 0.0, 0.0, 0.0),
        True, "Tester un dépassement intérieur sans chevauchement de carrosseries.",
    ),
    OvertakeScenarioDefinitionV384(
        "inside_pass_wide_clearance", "Dépassement intérieur avec marge élargie",
        "Variante de diagnostic à marge latérale accrue pour vérifier un duel en virage serré.",
        (0.0, -4.5, -4.5, -2.0, 0.0), (0.0, 0.0, 0.0, 0.0, 0.0),
        True, "Mesurer si une marge latérale accrue supprime le contact intermédiaire.",
    ),
    OvertakeScenarioDefinitionV384(
        "outside_pass", "Dépassement par l'extérieur",
        "L'attaquant prend l'espace extérieur avant de dépasser et de revenir.",
        (0.0, 2.0, 2.0, 1.0, 0.0), (0.0, 0.0, 0.0, 0.0, 0.0),
        True, "Tester une trajectoire d'attaque extérieure.",
    ),
    OvertakeScenarioDefinitionV384(
        "outside_pass_clearance", "Dépassement extérieur avec marge",
        "Variante de validation géométrique : l'attaquant conserve une marge latérale mesurable à l'extérieur pendant le dépassement.",
        (0.0, 3.0, 3.0, 1.5, 0.0), (0.0, 0.0, 0.0, 0.0, 0.0),
        True, "Tester un dépassement extérieur sans chevauchement de carrosseries.",
    ),
    OvertakeScenarioDefinitionV384(
        "side_by_side", "Duel côte à côte prolongé",
        "Les deux voitures conservent des lignes distinctes pendant une phase latérale prolongée.",
        (0.0, -2.0, -2.0, -2.0, 0.0), (0.0, 0.0, 0.0, 0.0, 0.0),
        False, "Tester la durée et la proximité d'un duel sans présumer du résultat.",
    ),
    OvertakeScenarioDefinitionV384(
        "aborted_attempt", "Tentative avortée",
        "L'attaquant amorce un décalage puis renonce et revient derrière le défenseur.",
        (0.0, -1.5, -1.5, -0.5, 0.0), (0.0, 0.0, 0.0, 0.0, 0.0),
        False, "Tester un renoncement propre sans forcer un dépassement.",
    ),
)


def get_overtake_scenario_v384(scenario_id: str) -> OvertakeScenarioDefinitionV384:
    for scenario in SCENARIOS_V384:
        if scenario.scenario_id == scenario_id:
            return scenario
    raise ValueError(f"Unknown V384 overtake scenario: {scenario_id}")


def build_overtake_scenario_plan_v384(
    source_run: LateralMotionRunV377,
    *,
    scenario_id: str,
    attacker_id: str,
    defender_id: str,
) -> OvertakePlanV381:
    """Build a V381-compatible plan on the source run's complete time span."""
    scenario = get_overtake_scenario_v384(scenario_id)
    car_ids = set(source_run.samples_by_car)
    if len(car_ids) != 18:
        raise ValueError("V384 requires exactly 18 cars")
    if attacker_id == defender_id or attacker_id not in car_ids or defender_id not in car_ids:
        raise ValueError("V384 requires two distinct cars present in the source run")
    if source_run.provenance != "SIMULATION_GENERATED_WITH_EXPLICIT_LATERAL_TARGETS":
        raise ValueError("V384 requires a V377-compatible source run")

    ordered_ids = sorted(car_ids)
    reference = source_run.samples_by_car[ordered_ids[0]]
    if len(reference) < 2:
        raise ValueError("V384 requires at least two synchronized timestamps")
    timestamps = tuple(row.timestamp_s for row in reference)
    if any(not isfinite(t) for t in timestamps) or any(b <= a for a, b in zip(timestamps, timestamps[1:])):
        raise ValueError("V384 source timestamps must be finite and strictly increasing")
    for cid in car_ids:
        if tuple(row.timestamp_s for row in source_run.samples_by_car[cid]) != timestamps:
            raise ValueError("V384 requires synchronized 18-car streams")

    start, end = timestamps[0], timestamps[-1]
    span = end - start
    phase_edges = tuple(start + span * fraction for fraction in (0.0, 0.25, 0.5, 0.75, 1.0))
    phases = (
        OvertakePhaseWindowV381("approach", phase_edges[0], phase_edges[1]),
        OvertakePhaseWindowV381("side_by_side", phase_edges[1], phase_edges[2]),
        OvertakePhaseWindowV381("exit", phase_edges[2], phase_edges[3]),
        OvertakePhaseWindowV381("return", phase_edges[3], phase_edges[4]),
    )
    target_times = phase_edges
    attacker_targets = tuple(
        LateralTargetV377(t, offset)
        for t, offset in zip(target_times, scenario.attacker_offsets_m)
    )
    defender_targets = tuple(
        LateralTargetV377(t, offset)
        for t, offset in zip(target_times, scenario.defender_offsets_m)
    )
    return OvertakePlanV381(
        attacker_id, defender_id, phases,
        {attacker_id: attacker_targets, defender_id: defender_targets},
    )


__all__ = [
    "OvertakeScenarioDefinitionV384", "SCENARIOS_V384",
    "get_overtake_scenario_v384", "build_overtake_scenario_plan_v384",
]
