from V184.diagnose_f1archive_historical_v184 import rows_from, shape

def test_rows_from_accepts_list_and_wrapped_payloads():
    assert rows_from([{"lap":1}])==[{"lap":1}]
    assert rows_from({"laps":[{"lap":2}]})==[{"lap":2}]
    assert rows_from({"unexpected":1})==[]

def test_shape_records_only_schema_and_two_sample_rows():
    payload={"laps":[{"driver_number":"5","lap_number":12},{"driver_number":"77","lap_number":9},{"driver_number":"44","lap_number":10}]}
    result=shape(payload)
    assert result["row_count"]==3
    assert result["first_row_keys"]==["driver_number","lap_number"]
    assert len(result["first_rows"])==2
