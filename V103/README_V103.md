# V103 — Safety Car, classification and championship integration

V103 is the additive end-to-end bridge from the validated race-control plan to
official points and season tables:

`V92 vehicle potential → V94 dry-tyre validation → V102 live Safety Car → V95 classification → V96 championship`.

## Contracts
- Existing V92 car potential and V94 tyre allocation are applied before V102.
- V102's live race result is wrapped in the existing V93 result structure.
- V95 applies the unchanged official 10/6/4/3/2/1 scale and tie-sharing logic.
- V96 aggregates the resulting driver and team points without new tie-breaks.
- A season preflights unique GP names and a stable 18-car driver/team roster.
- Each round may carry an explicit V98 Safety Car plan or no plan.

No sporting rules, coefficients, roster data or historical modules are modified.

## Limits
The underlying V102 limitations remain: no physical Safety Car speed, spatial
field compression, passing geometry or physical restart reordering.

## Tests
`python -m pytest -q V103/test_f1_safety_car_season_v103.py`


## Validation complète du calendrier

Le test de saison couvre désormais les **18 Grands Prix du calendrier V92** dans une seule exécution, avec une neutralisation Safety Car V98/V102 sur la première manche et les 17 autres sans plan Safety Car. Il contrôle les 18 classements, les 18 pilotes, les 6 équipes, les départs, les transitions, les lignes du journal physique et l'égalité des totaux pilotes/constructeurs. Résultat CI à suivre dans le tableau de bord.
