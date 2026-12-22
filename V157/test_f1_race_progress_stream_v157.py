import pytest
from f1_intralap_window_detector_v92 import TelemetrySampleV92
from f1_geometric_duel_resolution_v155 import PassingWindowGeometryV155, DriverDuelContextV155, resolve_geometric_duels_v155
from f1_race_progress_stream_v157 import CarProgressTickV157, ProgressStreamV157, to_v92_samples_v157

IDS=tuple(f"C{i:02d}" for i in range(18))
def tick(car,lap,t,d):
    return CarProgressTickV157(car,lap,t,d,180,70,0,0)

def stream(ticks):
    return ProgressStreamV157("Test GP",1000,IDS,tuple(ticks),"SIMULATION_GENERATED")

def test_adapts_explicit_ticks_to_v92():
    out=to_v92_samples_v157(stream([tick("C00",1,1,10),tick("C00",1,2,20)]))
    assert len(out)==2 and isinstance(out[0],TelemetrySampleV92)

def test_requires_exactly_18_unique_cars():
    s=ProgressStreamV157("Test GP",1000,IDS[:-1],(tick("C00",1,1,10),),"SIMULATION_GENERATED")
    with pytest.raises(ValueError): s.validate()

def test_rejects_non_monotonic_distance_over_time():
    # Input order is irrelevant; timestamps define the sequence.
    with pytest.raises(ValueError):
        to_v92_samples_v157(stream([tick("C00",1,1,20),tick("C00",1,2,10)]))

def test_rejects_unknown_car():
    with pytest.raises(ValueError):
        to_v92_samples_v157(stream([tick("UNKNOWN",1,1,10)]))

def test_rejects_out_of_circuit_distance():
    with pytest.raises(ValueError):
        to_v92_samples_v157(stream([tick("C00",1,1,1001)]))

def test_rejects_ambiguous_provenance():
    s=ProgressStreamV157("Test GP",1000,IDS,(tick("C00",1,1,10),),"GPS_MAYBE")
    with pytest.raises(ValueError): s.validate()

def duel_result(trailing_car_times):
    ticks=[]
    # Only the duel pair needs telemetry; all 18 IDs remain declared in the grid.
    for car,offset in (("C00",0.0),("C01",trailing_car_times)):
        ticks.extend([tick(car,1,1+offset,100),tick(car,1,2+offset,200),
                      tick(car,1,3+offset,300),tick(car,1,4+offset,400)])
    samples=to_v92_samples_v157(stream(ticks))
    ctx={car:DriverDuelContextV155(car,75,75) for car in IDS}
    return resolve_geometric_duels_v155("Test GP",samples,
        [PassingWindowGeometryV155("W1",150,250,1.0)],ctx,race_laps=1)

def test_geometric_resolver_confirms_defense_without_order_reversal():
    result=duel_result(0.2)
    assert len(result)==1
    assert result[0].outcome=="DEFENDED"
    assert result[0].exit_order_gap_s < 0

def test_geometric_resolver_confirms_overtake_only_on_exit_order_reversal():
    result=duel_result(0.2)
    # This fixture intentionally gives the trailing car a faster second half:
    # entry crossing is later, exit crossing is earlier.
    ticks=[]
    ticks.extend([tick("C00",1,1,100),tick("C00",1,2,200),tick("C00",1,3,300)])
    ticks.extend([tick("C01",1,1.2,100),tick("C01",1,2.2,200),tick("C01",1,2.8,300)])
    samples=to_v92_samples_v157(stream(ticks))
    ctx={car:DriverDuelContextV155(car,75,75) for car in IDS}
    result=resolve_geometric_duels_v155("Test GP",samples,
        [PassingWindowGeometryV155("W1",150,250,1.0)],ctx,race_laps=1)
    assert len(result)==1
    assert result[0].outcome=="PASS_COMPLETED"
    assert result[0].exit_order_gap_s > 0
