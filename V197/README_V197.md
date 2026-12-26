# V197 — contrôle croisé des positions enregistrées

## Objectif
V197 vérifie les rangs officiels OpenF1 au timestamp exact de chaque candidat, puis au premier timestamp commun suivant disponible pour les deux pilotes dans la capture V190.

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
