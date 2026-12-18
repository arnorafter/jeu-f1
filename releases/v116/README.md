# F1 game — V116 practice integration

## Purpose

This release adds the validated three-session free-practice workflow and its handoff into the existing V115 weekend orchestration.

## Included in the GitHub delta archive

- `src/f1_practice_weekend_v116.py`
- `tests/test_f1_practice_weekend_v116.py`
- `src/V53_official_driver_roster.csv`
- V116 README and release notes
- Dependency contract

The archive is `F1_V116_GitHub_Delta.tar.gz` in this directory.

## Validation

The full V116 release test log reports **116 tests passed, 0 failed**. The V116 integration test uses synthetic engineer ranges and qualifying lap times strictly as workflow fixtures. It does not claim that a qualifying lap-time formula or Q1/Q2/Q3 sporting format has been implemented.

## Preserved decisions

- Three free-practice sessions.
- Three parameter tests per session (nine total).
- Four previously validated practice programs.
- Repeated engineer ranges are narrowed by interval intersection.
- Exactly two distinct co-driver feedback items after FP3.
- Existing eight setup parameters are unchanged.
- No new sporting rules, setup optima, or chronometric coefficients are introduced.

## Artifact checksums

- Full runtime package `F1_Race_Engine_V116_Practice_Integration.zip`: `86b574cc1ec86a723e191fae86ff8a6ad52ba3cf509b4d3ca99fc02e38841aba`
- Full source bundle `F1_Race_Engine_V116_SourceBundle.zip`: `9c5bd50878d90afbceacadf1d84479f65bfb94b1e2513bee332cf182bcd2c6e2`
- GitHub delta archive `F1_V116_GitHub_Delta.tar.gz`: `aad5e6ed6f0dfb1fb35bb5a3d9da44a4e5fee20b1e332a1fcb3d8fe4d5df4f93`

## Scope note

The delta archive is an incremental backup, not a standalone copy of the complete engine. The full runtime package and source bundle remain the authoritative complete V116 artifacts. Upstream modules V109–V115 are required to run V116 from source.
