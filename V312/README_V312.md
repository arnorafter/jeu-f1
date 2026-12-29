# V312 — décomposition des contributions chronométriques pilote × GP

V312 décompose les 324 lignes V311 en contributions cumulées par pilote, par caractéristique et par Grand Prix. Il ne modifie ni les notes V304, ni les coefficients V2, ni les expositions V310, ni la formule V311.

## Contrôles
- Exactement 18 pilotes × 18 GP = 324 lignes, six caractéristiques.
- Chaque paire pilote-GP doit être unique.
- Sommes par caractéristique, pilote et GP réconciliées à la matrice source.
- Les plages par caractéristique sont indiquées comme non additives : leurs pilotes extrêmes peuvent différer et leurs plages ne doivent pas être additionnées pour reconstruire le spread global.
- Les conventions V311 sont recopiées telles quelles : événements à 100 %, aucune affinité, aucune compensation, cumul direct des 18 GP.

## Statut
Diagnostic explicatif uniquement. Aucun coefficient optimisé, aucune donnée sportive modifiée, aucune intégration au moteur de production. Le spread V311 reste le résultat diagnostique source, pas le benchmark historique 0,199 s/GP.

## Exécution
```bash
python V312/pilot_contribution_audit_v312.py
python -m pytest -q V312/test_pilot_contribution_audit_v312.py
```
