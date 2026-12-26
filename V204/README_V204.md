# V204 — recoupement rangs et distances GPS

## Objectif
Croiser les snapshots de classement V190 avec les distances GPS brutes V192, au timestamp candidat puis au premier snapshot de classement commun suivant.

## Méthode
- Comparer les rangs des deux pilotes uniquement aux timestamps de position exactement communs.
- Retenir le premier timestamp commun strictement postérieur à l'événement, s'il existe.
- Pour chaque snapshot de rang, encadrer l'horodatage avec le dernier et le premier timestamp GPS communs, puis calculer les distances GPS brutes enregistrées.
- Ne pas interpoler entre les deux mesures GPS.
- Conserver les changements de rang et les distances comme deux observations distinctes.

## Résultat observé — run 51937555990
- CI réussie : 5 tests unitaires ; téléchargement des artefacts V190 et V192 vérifiés ; audit complet ; artefact V204 publié : [17907319915](https://github.com/arnorafter/jeu-f1/actions/runs/51937555990/artifacts/17907319915).
- 48/48 candidats disposent d'un snapshot de position commun exactement au timestamp de l'événement.
- 7/48 événements disposent d'un snapshot de position commun suivant ; dans 5 cas le défenseur est devant au snapshot suivant, dans 2 cas l'ordre reste inchangé. Les 41 autres n'ont pas de snapshot commun postérieur dans la capture.
- Pour les 43 événements avec GPS apparié, les brackets GPS autour du snapshot candidat fournissent 86 mesures de distance : médiane 6,903 m, min 0 m, max 41,348 m.
- Parmi les 7 événements avec snapshot de position suivant, 6 ont aussi des brackets GPS disponibles (12 mesures) ; distances médiane 6,700 m, min 0 m, max 29,611 m. Le cas Japon 44/81 n'a pas de tour GPS apparié.
- Exemples des cinq changements d'ordre : Bahreïn 4/11 (+1,894 s), Japon 44/81 (+0,035 s, sans GPS apparié), Australie 20/23 (+0,388 s), Espagne 55/44 (+2,643 s), Abu Dhabi 63/10 (+0,047 s).
- Ces observations ne suffisent pas à confirmer un dépassement : les snapshots suivants sont rares, parfois éloignés dans le temps, et la distance GPS reste une distance point-à-point. Aucun seuil ni interpolation n'est appliqué.

## Garde-fous
- Aucun seuil temporel ou spatial ; aucun GPS interpolé.
- Un changement de rang n'est pas assimilé à un dépassement en piste.
- Une distance GPS est une distance entre points, pas entre carrosseries.
- pass_confirmed=false partout ; aucune règle sportive ou aucun coefficient modifié.

## Tests
PYTHONPATH=. pytest -q V204/test_position_gps_rank_crosscheck_v204.py

## Exécution
python -m V204.audit_position_gps_rank_crosscheck_v204 --v190 V190/overtake_telemetry_context_v190.json --v192 V192/full_lap_overtake_telemetry_v192.json
