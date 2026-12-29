# V306 — validated six-feature driver data

- 18 drivers × 6 direct ratings (FP, FM, VR, VL, AP, AM) are recorded in
  `driver_chronometric_data_v306.py`.
- The exact V4 coefficients are retained from V183's traceability document.
- This is a data-integration milestone, not a lap-time calculation release.
- The V183 note explicitly flags circuit exposures as partly estimated and
  does not establish a validated neutral baseline/formula for the 18-GP run.
  Therefore this version validates the matrix and coefficients without
  inventing exposure values or publishing fabricated 324 driver/GP results.
- Existing general 12-feature profiles, car/chassis data, setup rules, tyres,
  race rules, and Q1/Q2-only qualification flow are untouched.
- No Q3 is introduced.

## Reproductibilité

La validation automatisée est exécutée par GitHub Actions sur chaque modification de `V306/**` :

```bash
python -m unittest V306/test_driver_chronometric_data_v306.py -v
```

Le contrôle porte sur l'intégrité de la matrice et l'exactitude des coefficients ; il ne constitue pas une validation des chronos de course.
