# Restored V86 runtime dependency payload

Recovered from the original V60 integrated research package in the project Library, without rewriting historical modules.

Archive: `RUNTIME/V86_RUNTIME_DEPENDENCIES_V39-V53.zip`

SHA-256:
- f1_driver_ai_v51.py — ee00af88542b7bc3cc852feace0d0f4bdb062672fb0918b9964a5c9083d19fd5
- f1_race_field_v50.py — cd62f4da81610ccddfbfdb11566951cec0b6bc7f3041870b91de18a7c920d666
- f1_race_physics_v40.py — 4646add0802235264e54d4590f80f88e4f93d22df126de55ce6f52e4c1c9a22e
- f1_engine_reliability_v41.py — 924b259fe8c00f8a858c28f2283015624da33407eb761236cd18373aea9a3f2a
- f1_integrated_physics_v41.py — 123906024c82dd0b964854a5cafa47b743264fa3a8904e51cd13445f2963d0a0
- V53_official_driver_roster.csv — c740afcc4bed5c5fea860f5be8e4bcfbd45424336e774e2f38280aace26b9057

A GitHub Actions workflow now extracts these exact files and runs V86–V90 test suites from a clean checkout. The result must be inspected after the workflow completes; this commit itself does not claim that the CI tests passed.
