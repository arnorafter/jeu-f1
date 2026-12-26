# V196 — recoupement des candidats avec les stands et le Race Control

## Résultat vérifié — run V196
- CI réussie : [exécution 51932635346](https://github.com/arnorafter/jeu-f1/actions/runs/51932635346), tests et jointure terminés avec succès.
- Artefact : [17906077756](https://github.com/arnorafter/jeu-f1/actions/runs/51932635346/artifacts/17906077756).
- 48 candidats sur les 18 circuits sont joints aux contextes V190 et transitions V195.
- Les 48 paires disposent d'au moins un arrêt aux stands dans le contexte de la course complète. Le décalage absolu entre l'événement et l'arrêt le plus proche par pilote va de 472,850 s à 4 101,635 s (médiane 1 723,430 s). Ces arrêts ne sont donc pas assimilés à des arrêts au moment du candidat ; les offsets exacts restent dans le rapport.
- 45 événements ont au moins un message Race Control mentionnant l'un des deux pilotes quelque part dans la séance ; seuls 2 ont un message mentionnant les deux. Ces mentions peuvent être éloignées de l'événement.
- Exemple du seul changement longitudinal positif vers négatif (Espagne, pilote 55 contre pilote 44) : l'arrêt le plus proche du pilote 55 est 1 234,684 s après l'événement et celui du pilote 44 est 1 315,285 s après. Le message le plus proche mentionnant les deux pilotes est 1 599,105 s après. Aucun de ces éléments ne prouve une cause ou un dépassement.
- Les 30 autres comparaisons restent sans changement de signe ; aucun dépassement n'est confirmé.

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
