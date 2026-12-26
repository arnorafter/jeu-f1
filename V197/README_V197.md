# V197 — contrôle croisé des positions enregistrées

## Résultat vérifié — run V197
- CI réussie : [exécution 51933177372](https://github.com/arnorafter/jeu-f1/actions/runs/51933177372), tests et audit terminés avec succès.
- Artefact : [17906073910](https://github.com/arnorafter/jeu-f1/actions/runs/51933177372/artifacts/17906073910).
- 48/48 candidats ont un snapshot de position commun aux deux pilotes au timestamp exact de l'événement ; dans les 48, l'attaquant est devant dans ce snapshot.
- 7 événements disposent ensuite d'un nouveau timestamp commun dans la capture : 5 montrent le défenseur repasser devant, 2 conservent l'attaquant devant. Les 41 autres n'ont pas de snapshot commun postérieur dans la capture.
- Les cinq inversions surviennent au premier snapshot commun suivant, entre 0,035 s et 2,643 s après l'événement : Bahreïn (4/11), Japon (44/81), Australie (20/23), Espagne (55/44) et Abu Dhabi (63/10).
- Croisement avec la projection GPS V195 : 1 inversion concorde (Espagne 55/44) ; 2 inversions de rang ne sont pas détectées par la projection GPS (Australie 20/23 et Abu Dhabi 63/10) ; les deux autres n'ont pas de comparaison GPS possible (géométrie ou tour manquant).
- Ce désaccord est conservé comme tel : la position enregistrée et la projection GPS ne sont pas arbitrées automatiquement. Aucun dépassement n'est confirmé.

## Méthode
- Jointure exacte avec les candidats V190 et les transitions longitudinales V195.
- Comparaison des positions des deux pilotes au timestamp exact de l'événement.
- Si disponible, comparaison au premier timestamp commun strictement postérieur.
- Aucun rang, timestamp ou échantillon n'est interpolé.

## Garde-fous
- Un changement de rang dans le flux position reste un diagnostic, pas une confirmation de dépassement en piste.
- Les candidats sans snapshot commun après l'événement restent explicitement signalés.
- Les désaccords entre le flux position et la projection GPS sont conservés, pas arbitrés automatiquement.
- Aucun placement latéral, seuil, fenêtre, coefficient ou règle sportive n'est inféré ou modifié.
- `pass_confirmed=false` pour tous les candidats.

## Exécution
`python -m V197.audit_position_feed_crosscheck_v197 --v190 V190/overtake_telemetry_context_v190.json --v195 V195/bracketed_order_transitions_v195.json`

## Tests
`PYTHONPATH=. pytest -q V197/test_audit_position_feed_crosscheck_v197.py`
