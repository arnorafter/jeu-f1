# V294 — pooling multi-saison du transit pit lane

V294 étend la collecte pit lane sur les années OpenF1 disponibles (2024–2026), en résolvant chaque meeting et sa session Race via V292. Les observations sont filtrées pour ne conserver que les passages avec `lane_duration` et `stop_duration` finis, un transit cohérent, une durée de voie entre 15 et 45 secondes et un arrêt stationnaire inférieur à 10 secondes.

La valeur injectée reste strictement `median(lane_duration - stop_duration)` : elle exclut l'immobilisation, car V91 ajoute déjà le changement de pneus séparément. Ce n'est pas la perte nette par rapport à un tour normal sur la piste. La fenêtre 15–45 s écarte les longues attentes/arrêts atypiques ; elle ne prétend pas identifier parfaitement les neutralisations, faute d'un filtrage race-control dédié dans cette version.

- Une année sans meeting, une session absente ou une réponse sans durées complètes est enregistrée comme année ignorée.
- Si aucune observation valide n'existe pour le GP, la source échoue sans valeur de remplacement.
- Les circuits Hockenheim et Nürburgring, hors OpenF1 2023+, restent sans source et doivent être traités historiquement.
- L'adaptateur n'agit que si `openf1_auto_resolve: true` est explicitement présent. Les valeurs pit lane déjà fournies restent prioritaires.

Test : `python -m pytest -q V294/test_openf1_pit_lane_pool_v294.py`.


## Source et définition retenue

V294 ne confond pas le transit dans la voie des stands avec la perte nette par rapport à un tour normal. Les métriques de perte nette publiées à partir des tours entrée/sortie sont différentes de la durée de transit. Le moteur V91 ajoutant déjà séparément l'immobilisation/changement de pneus, V294 ne conserve que `lane_duration - stop_duration`.

La documentation F1 Analytics indique que la mesure de perte nette par circuit repose sur `(in-lap + out-lap) - 2 × médiane des tours propres`, et précise qu'elle n'est ni le temps de voie ni le temps stationnaire : https://datafield.dev/formula-one-analytics/part-01/chapter-10/ (section 10.6). Son appendice indique également que la durée stationnaire OpenF1 est absente en 2023 et partielle en 2024, puis plus fréquente en 2025–2026 : https://datafield.dev/formula-one-analytics/appendices/d-metric-encyclopedia.html. C'est la raison du pooling 2024–2026.

Les rapports FIA historiques de Hockenheim 2019 et Nürburgring 2020 exposent le champ de durée totale de pit stop, sans durée stationnaire séparée. Ils sont conservés comme références historiques, mais ne sont pas utilisés tels quels pour alimenter V91.
