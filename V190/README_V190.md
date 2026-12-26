# V190 — recoupement local des candidats de dépassement

V190 prélève, pour chaque circuit historique disponible, les trois premiers événements OpenF1 dans l'ordre chronologique (paramètre modifiable), puis récupère les flux position, location et car_data pour les deux pilotes autour de l'horodatage source. Les contextes pit et Race Control sont également conservés.

## Méthode et limites
- La fenêtre de capture est ±3 secondes autour de l'événement ; elle sert uniquement à extraire les échantillons locaux et n'est jamais un seuil de validation sportive.
- Les requêtes groupent les deux numéros de pilote dans le même appel, conformément au support des paramètres dupliqués annoncé par OpenF1.
- La position peut corroborer un changement de classement ; les flux pit et Race Control aident à examiner les causes alternatives.
- Les coordonnées location sont approximatives et n'indiquent pas la position latérale sur la piste. Elles ne suffisent donc pas à établir la géométrie d'un dépassement.
- Chaque événement reste `UNCLASSIFIED_REQUIRES_MANUAL_AND_GEOMETRIC_REVIEW`. Aucun passage n'est automatiquement confirmé et aucune fenêtre V92 n'est promue.

Documentation source : https://openf1.org/docs/ (Overtakes, Pit, Position, Location, Car data). L'API indique que les données historiques sont gratuites à partir de 2023 ; le workflow utilise uniquement ces données publiques.

## Exécution
```bash
PYTHONPATH=. pytest -q V190/test_collect_overtake_telemetry_context_v190.py
python -m V190.collect_overtake_telemetry_context_v190 --year 2024 --sample-per-circuit 3
```
Le collecteur applique 2,1 secondes entre requêtes et produit un artefact JSON. Le prélèvement est volontairement borné et non exhaustif ; les candidats non prélevés restent non examinés.


## Collecte réelle vérifiée — 26 décembre 2026

Workflow complet : [51921943826](https://github.com/arnorafter/jeu-f1/actions/runs/51921943826), succès, 6 tests passés. Artefact : [v190-overtake-telemetry-context-2024](https://github.com/arnorafter/jeu-f1/actions/runs/51921943826/artifacts/17902446818).

- 16 sessions de course 2024 couvertes sur les 18 circuits cibles.
- 48 candidats échantillonnés (3 par session couverte).
- 2 150 échantillons location et 2 158 échantillons car_data.
- Inspection de l'artefact : pour les 48 candidats, les deux pilotes sont présents dans les flux position, location et car_data.
- Hockenheim et Nürburgring restent explicitement dans les 18 cibles ; leur complément historique est fourni par V191/Jolpica.
