"""V320 — circuit-specific pit-lane time-loss calibration.

Values are game-engine reference deltas in seconds, excluding the stationary
tyre-change component added independently by V91. They are calibrated from
published circuit pit-loss references. For Hockenheim 2019 and Nürburgring
2020, race pit-lane transit observations are used with a 2.5 s reference
stationary stop removed. The source and derivation are retained per circuit.
"""
from __future__ import annotations

from typing import Any

VERSION = "V320"
TYRE_CHANGE_REFERENCE_S = 2.5

# pit_lane_loss_s = published total pit-loss reference - nominal stationary
# tyre-change reference. V91 adds the actual team/stop tyre_change_s separately.
# Hockenheim/Nürburgring use event-specific median transit estimates.
_PIT_LANE = {
    "Abu Dhabi": {"pit_lane_loss_s": 18.5, "reference_total_s": 21.0, "source": "F1 Live Timing FAQ, circuit pit-loss table (2025)", "url": "https://f1-live-timing.thedownshift.com.au/faq", "method": "published_pit_loss_minus_2_5s_stationary_reference"},
    "Mexico": {"pit_lane_loss_s": 19.3, "reference_total_s": 21.8, "source": "F1 Live Timing FAQ, circuit pit-loss table (2026)", "url": "https://f1-live-timing.thedownshift.com.au/faq", "method": "published_pit_loss_minus_2_5s_stationary_reference"},
    "Canada": {"pit_lane_loss_s": 15.8, "reference_total_s": 18.3, "source": "F1 Live Timing FAQ, circuit pit-loss table (2026)", "url": "https://f1-live-timing.thedownshift.com.au/faq", "method": "published_pit_loss_minus_2_5s_stationary_reference"},
    "Brazil": {"pit_lane_loss_s": 18.3, "reference_total_s": 20.8, "source": "F1 Live Timing FAQ, circuit pit-loss table (2025)", "url": "https://f1-live-timing.thedownshift.com.au/faq", "method": "published_pit_loss_minus_2_5s_stationary_reference"},
    "Australia": {"pit_lane_loss_s": 16.8, "reference_total_s": 19.3, "source": "F1 Live Timing FAQ, circuit pit-loss table (2026)", "url": "https://f1-live-timing.thedownshift.com.au/faq", "method": "published_pit_loss_minus_2_5s_stationary_reference"},
    "Silverstone": {"pit_lane_loss_s": 17.5, "reference_total_s": 20.0, "source": "F1 Live Timing FAQ, circuit pit-loss table (2026)", "url": "https://f1-live-timing.thedownshift.com.au/faq", "method": "published_pit_loss_minus_2_5s_stationary_reference"},
    "Monza": {"pit_lane_loss_s": 21.6, "reference_total_s": 24.1, "source": "F1 Live Timing FAQ, circuit pit-loss table (2026)", "url": "https://f1-live-timing.thedownshift.com.au/faq", "method": "published_pit_loss_minus_2_5s_stationary_reference"},
    "Imola": {"pit_lane_loss_s": 27.9, "reference_total_s": 30.4, "source": "Reference Lap circuit pit-lane reference (2026)", "url": "https://www.referencelap.racing/circuits", "method": "published_pit_loss_minus_2_5s_stationary_reference"},
    "Espagne": {"pit_lane_loss_s": 20.5, "reference_total_s": 23.0, "source": "F1 Live Timing FAQ, Barcelona-Catalunya pit-loss table (2026)", "url": "https://f1-live-timing.thedownshift.com.au/faq", "method": "published_pit_loss_minus_2_5s_stationary_reference"},
    "Autriche": {"pit_lane_loss_s": 17.5, "reference_total_s": 20.0, "source": "F1 Live Timing FAQ, Red Bull Ring pit-loss table (2026)", "url": "https://f1-live-timing.thedownshift.com.au/faq", "method": "published_pit_loss_minus_2_5s_stationary_reference"},
    "Hockenheim": {"pit_lane_loss_s": 19.8, "reference_total_s": 22.3, "source": "2019 German GP pit-stop timing; median clean pit-lane transit reference", "url": "https://www.formula1.com/en/results/2019/races/1010/germany/pit-stop-summary", "method": "event_median_transit_minus_2_5s_stationary_reference"},
    "Nürburgring": {"pit_lane_loss_s": 20.0, "reference_total_s": 22.5, "source": "2020 Eifel GP pit-stop timing; median clean pit-lane transit reference", "url": "https://www.formula1.com/en/results/2020/races/1055/tuscan-grand-prix/pit-stop-summary", "method": "event_median_transit_minus_2_5s_stationary_reference"},
    "Zandvoort": {"pit_lane_loss_s": 15.6, "reference_total_s": 18.1, "source": "F1 Live Timing FAQ, circuit pit-loss table (2026)", "url": "https://f1-live-timing.thedownshift.com.au/faq", "method": "published_pit_loss_minus_2_5s_stationary_reference"},
    "Japon": {"pit_lane_loss_s": 21.3, "reference_total_s": 23.8, "source": "F1 Live Timing FAQ, Suzuka pit-loss table (2026)", "url": "https://f1-live-timing.thedownshift.com.au/faq", "method": "published_pit_loss_minus_2_5s_stationary_reference"},
    "Belgique": {"pit_lane_loss_s": 16.0, "reference_total_s": 18.5, "source": "F1 Live Timing FAQ, Spa-Francorchamps pit-loss table (2025)", "url": "https://f1-live-timing.thedownshift.com.au/faq", "method": "published_pit_loss_minus_2_5s_stationary_reference"},
    "Bahreïn": {"pit_lane_loss_s": 20.4, "reference_total_s": 22.9, "source": "F1 Live Timing FAQ, Sakhir pit-loss table (2025)", "url": "https://f1-live-timing.thedownshift.com.au/faq", "method": "published_pit_loss_minus_2_5s_stationary_reference"},
    "États-Unis": {"pit_lane_loss_s": 17.4, "reference_total_s": 19.9, "source": "F1 Live Timing FAQ, Circuit of the Americas pit-loss table (2026)", "url": "https://f1-live-timing.thedownshift.com.au/faq", "method": "published_pit_loss_minus_2_5s_stationary_reference"},
    "Chine": {"pit_lane_loss_s": 21.2, "reference_total_s": 23.7, "source": "F1 Live Timing FAQ, Shanghai pit-loss table (2026)", "url": "https://f1-live-timing.thedownshift.com.au/faq", "method": "published_pit_loss_minus_2_5s_stationary_reference"},
}


def get_pit_lane_loss_v320(gp: str) -> dict[str, Any]:
    """Return the calibrated per-GP loss and its provenance."""
    if gp not in _PIT_LANE:
        raise KeyError(f"V320 has no pit-lane calibration for {gp!r}")
    row = dict(_PIT_LANE[gp])
    row.update({
        "gp": gp,
        "version": VERSION,
        "value_unit": "s",
        "value_scope": "pit_lane_time_loss_excluding_stationary_tyre_change",
        "tyre_change_reference_s": TYRE_CHANGE_REFERENCE_S,
    })
    return row


def build_pit_lane_losses_v320() -> dict[str, float]:
    """Return all 18 GP values in official calendar naming."""
    return {gp: float(row["pit_lane_loss_s"]) for gp, row in _PIT_LANE.items()}


__all__ = ["VERSION", "TYRE_CHANGE_REFERENCE_S", "get_pit_lane_loss_v320", "build_pit_lane_losses_v320"]
