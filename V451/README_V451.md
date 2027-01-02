# V451 — strict wheel payload gate

V451 is a runtime type adapter around the unchanged V450 manifest validator. It rejects malformed containers and primitive types predictably before delegating semantic validation to V450.

Run: `python -m unittest V451.test_strict_wheel_geometry_payload_v451 V450.test_vehicle_wheel_geometry_manifest_v450 -v`

Compile: `python -m compileall -q V450 V451`

All test records are synthetic QA fixtures. No production wheel dimensions are supplied by V451.
