# V196 — recoupement des candidats avec les stands et le race control

## Objectif
V196 joint les diagnostics longitudinaux V195 aux arrêts aux stands et messages Race Control déjà collectés dans V190 pour les mêmes candidats OpenF1.

## Méthode
- Jointure exacte sur session, horodatage, pilote attaquant et pilote dépassé.
- Pour chaque pilote, recherche du dernier arrêt enregistré avant/à l'événement et du premier après/à l'événement ; les écarts temporels signés sont conservés.
- Pour le Race Control, conservation des messages les plus proches de l'événement, des messages mentionnant l'un des deux pilotes et des messages mentionnant les deux.
- Les messages sont rapprochés par leurs dates et leur contenu ; aucun seuil de proximité ou de pertinence n'est ajouté.

## Garde-fous
- Le contexte de course sert à l'audit, pas à confirmer un dépassement.
- Chaque événement conserve `pass_confirmed=false`.
- Les arrêts éloignés dans le temps sont affichés comme contexte avec leur décalage, jamais supposés responsables de l'événement.
- Les messages Race Control sont conservés comme texte source ; aucune causalité n'est inférée.
- Aucun seuil, fenêtre, coefficient ou règle sportive n'est modifié.

## Exécution
`python -m V196.audit_pit_race_control_context_v196 --v190 V190/overtake_telemetry_context_v190.json --v195 V195/bracketed_order_transitions_v195.json`

## Tests
`PYTHONPATH=. pytest -q V196/test_audit_pit_race_control_context_v196.py`
