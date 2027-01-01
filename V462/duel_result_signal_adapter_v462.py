"""V462 — translate explicit V155 geometric duel outcomes into live race signals.

This adapter never infers a duel from standings or lap-time gaps. Its input must
be an explicit V155 result based on entry and exit crossing order.
"""
from __future__ import annotations

from typing import Iterable

from V155.f1_geometric_duel_resolution_v155 import GeometricDuelResultV155
from V258.live_grand_prix_interaction_v258 import RaceSignalV258


def duel_results_to_signals_v462(
    results: Iterable[GeometricDuelResultV155],
) -> tuple[RaceSignalV258, ...]:
    signals = []
    seen = set()
    for result in results:
        if result.outcome not in {"PASS_COMPLETED", "DEFENDED"}:
            raise ValueError("V462 accepts only explicit V155 PASS_COMPLETED or DEFENDED outcomes")
        if not result.attacker_car_id or not result.defender_car_id:
            raise ValueError("V462 duel result requires attacker and defender IDs")
        if result.attacker_car_id == result.defender_car_id:
            raise ValueError("V462 attacker and defender must be different cars")
        if result.lap < 1 or not result.window_id:
            raise ValueError("V462 duel result requires a valid lap and window")
        if result.outcome == "PASS_COMPLETED" and result.exit_order_gap_s <= 0:
            raise ValueError("V462 completed pass requires attacker-first exit order")
        if result.outcome == "DEFENDED" and result.exit_order_gap_s > 0:
            raise ValueError("V462 defended duel requires defender-first or tied exit order")
        key = (result.lap, result.window_id, result.attacker_car_id, result.defender_car_id)
        if key in seen:
            raise ValueError("V462 duplicate duel result")
        seen.add(key)
        passed = result.outcome == "PASS_COMPLETED"
        kind = "OVERTAKE_CONFIRMED" if passed else "DEFENCE_CONFIRMED"
        message = (
            f"{result.attacker_car_id} dépasse {result.defender_car_id}."
            if passed else
            f"{result.defender_car_id} résiste à l'attaque de {result.attacker_car_id}."
        )
        signals.append(RaceSignalV258(
            event_id=f"v462-duel-{result.lap}-{result.window_id}-{result.attacker_car_id}-{result.defender_car_id}",
            lap=result.lap,
            kind=kind,
            message=message,
            priority=80,
            requires_decision=False,
            facts={
                "attacker_id": result.attacker_car_id,
                "defender_id": result.defender_car_id,
                "window_id": result.window_id,
                "entry_gap_s": result.entry_gap_s,
                "exit_order_gap_s": result.exit_order_gap_s,
                "outcome": result.outcome,
                "evidence": result.evidence,
            },
        ))
    return tuple(signals)


__all__ = ["duel_results_to_signals_v462"]
