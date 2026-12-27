# V184 — audit du run 51157357552

Date : 2026-12-22  
Branche : `v184-historical-circuit-geometry-telemetry`  
Commit testé : `5559195255b7c58157abeca48f6271aa4ea3b530`  
Workflow : [run 51157357552](https://github.com/arnorafter/jeu-f1/actions/runs/51157357552)  
Artefact : `v184-historical-qualifying-raw`  
SHA-256 ZIP : `38e7b727dc1ef8a347f24a9efa0bc64a13b15a0110877fda35123be6a1b7e29d`

## Résultat réel

Le job GitHub Actions affiche une conclusion `success`, et les quatre tests unitaires passent. Cependant, l'étape de collecte Python termine avec le code de sortie 1. L'artefact a été produit parce que l'étape d'upload s'exécute malgré l'échec de collecte.

| Session | Statut | Tours valides | Erreur |
|---|---|---:|---|
| Hockenheim — qualifications 2019 | FAILED | 0 | `DataNotLoadedError` |
| Nürburgring — qualifications 2020 | FAILED | 0 | `DataNotLoadedError` |

FastF1 3.6.1 indique dans les logs que les requêtes de session, pilotes, statut, chronométrage, car_data et position_data échouent à charger les données. Le collecteur accède ensuite à `session.laps`, ce qui déclenche `DataNotLoadedError: The data you are trying to access has not been loaded yet. See Session.load`.

Bilan : `collected_sessions=0`, `required_sessions=2`, `all_sessions_complete=false`. Aucun CSV télémétrique de tour n'a été collecté.

## Décision de qualité

- Ne pas compter Hockenheim ni Nürburgring parmi les circuits télémétriquement validés.
- Les géométries restent des candidates uniquement ; le Nürburgring doit encore être confirmé pour la configuration GP.
- Ne pas lancer l'alignement GPS sans flux position/car_data.
- Ne pas considérer le statut global du workflow comme preuve de réussite de la collecte.
- Aucun score pilote, aucune seconde, aucun coefficient n'a été calculé ou modifié.
- La caractéristique « Qualifications » du jeu reste hors périmètre.

## Prochaine action

Corriger le workflow pour que l'échec de collecte rende le run explicitement rouge, puis diagnostiquer la disponibilité des endpoints FastF1 depuis le runner (réponses HTTP / cache / données historiques). Relancer seulement après ajout d'un contrôle explicite `session.api_path`/données chargées et d'un test empêchant un faux succès. Ne pas contourner l'échec par interpolation ou données synthétiques.
