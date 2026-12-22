import pandas as pd
from V184.collect_historical_qualifying_v184 import select_reference_laps

def test_selects_six_fastest_accurate_non_pit_laps():
    laps = pd.DataFrame({
        "LapTime": pd.to_timedelta([91, 89, 90, 88, 87, 86, 85, 84], unit="s"),
        "IsAccurate": [True, True, True, True, True, True, False, True],
        "PitInTime": [None, None, None, None, None, None, None, pd.Timedelta(seconds=83)],
        "PitOutTime": [None] * 8,
        "DriverNumber": ["1"] * 8,
        "LapNumber": list(range(1, 9)),
    })
    result = select_reference_laps(laps, 6)
    assert list(result["LapNumber"]) == [6, 5, 4, 3, 2, 1]

def test_never_fabricates_more_laps_than_available():
    laps = pd.DataFrame({
        "LapTime": pd.to_timedelta([90, 91], unit="s"),
        "IsAccurate": [True, False],
        "DriverNumber": ["1", "2"],
        "LapNumber": [1, 2],
    })
    assert len(select_reference_laps(laps, 6)) == 1
