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
