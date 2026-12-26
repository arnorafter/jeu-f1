# V191 — complément historique Hockenheim / Nürburgring

Ce lot complète les deux circuits absents des sessions OpenF1 2024 sans les retirer du périmètre des 18 circuits.

| Circuit cible | Saison source | Épreuve | Source |
|---|---:|---|---|
| Allemagne — Hockenheim | 2019, manche 11 | Grand Prix d'Allemagne | Jolpica |
| Allemagne — Nürburgring | 2020, manche 11 | Grand Prix de l'Eifel | Jolpica |

FastF1 a été testé en CI, mais les flux timing et télémétrie de Formula 1 ont refusé de fournir les données sans authentification. Aucun identifiant F1 n'est requis ni demandé pour la solution de repli.

Le collecteur utilise l'API historique publique Jolpica (successeur communautaire d'Ergast) :
- métadonnées de la course pour vérifier le circuit exact ;
- classement de position à chaque fin de tour et temps au tour ;
- arrêts aux stands comme contexte alternatif ;
- pagination contrôlée et vérification du nombre de lignes reçues.

## Limites à respecter

Les inversions d'ordre entre deux passages de ligne sont uniquement des candidats. Ces données ne fournissent ni GPS, ni vitesse instantanée, ni placement latéral, ni état DRS. Un changement de position peut résulter des stands, d'un abandon ou d'une autre situation de course. Aucun candidat n'est confirmé comme dépassement en piste et aucune fenêtre V92 n'est promue.

La documentation Jolpica précise que les données de tours existent depuis 1996 et expose les positions et temps par pilote et par tour : https://github.com/jolpica/jolpica-f1/blob/main/docs/endpoints/laps.md

## Exécution

```bash
python -m pip install requests pytest
PYTHONPATH=. pytest -q V191/test_collect_missing_circuit_telemetry_v191.py
python -m V191.collect_missing_circuit_telemetry_v191
```

Aucun service payant ni secret n'est utilisé.


## Collecte réelle vérifiée — 26 décembre 2026

Workflow complet : [51923414425](https://github.com/arnorafter/jeu-f1/actions/runs/51923414425), succès, 8 tests passés. Artefact : [v191-hockenheim-nurburgring-telemetry](https://github.com/arnorafter/jeu-f1/actions/runs/51923414425/artifacts/17902333794).

| Circuit | Tours récupérés | Arrêts | Candidats extraits |
|---|---:|---:|---:|
| Hockenheim 2019 | 73 | 78 | 100 |
| Nürburgring 2020 | 68 | 33 | 100 |

Le prélèvement est plafonné à 100 changements d'ordre par circuit. Ces 200 éléments sont des candidats de changement de classement à la fin d'un tour, pas 200 dépassements confirmés. Ils ne permettent pas de calibrer la géométrie latérale ni les fenêtres V92.
