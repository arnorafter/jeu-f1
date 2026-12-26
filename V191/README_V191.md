# V191 — complément historique Hockenheim / Nürburgring

Ce lot complète la couverture OpenF1 2024 pour les deux circuits historiques qui n'ont pas de session Race dans cette source/année. Il ne les retire pas du calendrier cible.

| Circuit cible | Saison source | Épreuve |
|---|---:|---|
| Allemagne — Hockenheim | 2019 | Grand Prix d'Allemagne |
| Allemagne — Nürburgring | 2020 | Grand Prix de l'Eifel |

FastF1 est utilisé comme source distincte de télémétrie historique. Le collecteur recherche les inversions d'ordre entre classements de tours consécutifs, puis conserve séparément les canaux voiture (vitesse, régime, rapport, accélérateur, frein, DRS) et position (X/Y/Z). Il conserve aussi les champs pit-in/pit-out des tours correspondants.

## Garde-fous

- Une inversion d'ordre au passage d'un tour est un candidat, pas une preuve de dépassement en piste.
- Les stands, les tours non terminés, les abandons et les données de chronométrage peuvent expliquer une inversion.
- Les flux voiture et position sont exportés séparément ; aucune trajectoire ou valeur n'est créée par interpolation dans ce collecteur.
- Les coordonnées doivent être examinées avec la géométrie propre au circuit ; aucun candidat n'est automatiquement promu.
- Les fenêtres V92 restent bloquées tant que la validation empirique complète n'est pas acquise.

## Exécution

```bash
python -m pip install fastf1 pytest
PYTHONPATH=. pytest -q V191/test_collect_missing_circuit_telemetry_v191.py
python -m V191.collect_missing_circuit_telemetry_v191
```

Le cache FastF1 évite de télécharger plusieurs fois les mêmes sessions. Aucun service payant ni clé privée n'est requis.
