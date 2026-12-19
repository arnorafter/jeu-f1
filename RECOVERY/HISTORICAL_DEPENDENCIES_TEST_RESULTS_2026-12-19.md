# Historical dependency recovery — 2026-12-19 (corrected)

## Located source archives

Recovered from the project Library under `/F1_Management_Game/Dev/`:
- `F1_Race_Physics_V40_research_package.zip`
- `F1_Race_Physics_V41_research_package.zip`
- `F1_Race_Physics_V50_research_package.zip`
- `F1_Race_Physics_V51_research_package.zip`
- `F1_Race_Physics_V53_research_package.zip`

A consolidated core-source archive has been assembled in the working environment. It contains the original V39/V40/V41/V50/V51/V52/V53 Python modules and the official V53 roster CSV. It is not yet a GitHub repository asset.

## Fresh test execution

| Test scope | Result |
|---|---:|
| Recovered historical dependency tests (V39, V40, V41, V50, V51, V52, V53) | **91 passed, 0 failed** |
| V87 Safety Car controller tests | **5 passed, 0 failed** |
| V88 bridge tests | **5 passed, 0 failed** |
| V89 bridge tests after the fix below | **5 passed, 0 failed** |

Total freshly executed: **106 passed, 0 failed** across these targeted suites.

The previous report's figures of 68 and 182 were inaccurate; use the verified counts above. No complete V86 18-car integration test is claimed yet.

## Integration fix committed

V89 previously reused V88's strict single-lap snapshot converter, which made its own lapped-car release scenario impossible to exercise. V89 now accepts a field-control snapshot with per-car completed-lap counters and validates IDs and state. Commit: `122b4628a4979ba957ab01eac946bde07d715d73`.

Important limitation: the current V86 `RaceStandingV86` rows expose the same race-lap index for every car and do not yet model per-car completed-lap counts. Therefore the V89 synthetic lapped-car tests pass, but genuine lapped-car integration from V86 remains unfinished.

## GitHub source payload status

The original source modules and CSV have been extracted and tested locally. A compact ZIP is available as a conversation artifact, but the GitHub connector available in this session exposes text-file and Git-blob creation only; it does not provide a binary-file upload operation from a local file reference. Consequently the ZIP and extracted historical source files are **not yet present in the GitHub tree**. This report does not claim that they are.

No frozen sporting rules, scoring, or coefficients have been changed.
