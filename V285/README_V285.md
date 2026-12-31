# V285 — validation des stratégies pneus du joueur

V285 ajoute un contrôle serveur des stratégies explicitement saisies par le joueur dans l'écran Nouvelle partie V113.

## Parcours livré
- L'écran permet de choisir un GP et l'un des trois pilotes de l'écurie dirigée.
- Pour chaque fiche, le joueur renseigne le composé de départ, le nombre d'arrêts (1 à 3), puis le tour et le composé de chaque arrêt.
- Les brouillons incomplets sont conservés localement et ne sont pas transmis comme stratégies valides.
- Le bouton de vérification transmet les 54 fiches (18 GP × 3 pilotes) à `POST /api/new-game/validate-tyre-strategies`.
- V285 vérifie le roster officiel, le calendrier exact et les distances de course sourcées V272, puis réutilise le validateur sportif V284/V94.

## Règles vérifiées
- Composés slicks autorisés : Soft, Medium, Hard.
- Au moins deux composés slicks distincts pendant la course.
- Maximum quatre trains slicks en course, après réservation des deux trains d'essais.
- Tours d'arrêt entiers, uniques et strictement avant le dernier tour.
- Aucun composé ni tour d'arrêt n'est prérempli ou généré.

## Limites conservées
La validation ne lance pas de simulation. Elle ne génère pas les stratégies des cinq écuries IA et ne prétend pas résoudre la météo, la dégradation des pneus, la perte de temps de voie des stands ou la physique pluie/intermédiaire. Les choix joueur sont sauvegardés dans le brouillon, mais leur raccordement au lanceur V119 attend encore la politique de stratégie des adversaires et les entrées de course restantes.

## Tests
`python -m pytest -q V285/test_player_tyre_strategy_draft_v285.py`

Le workflow V284/V285 exécute aussi les tests API/UI ciblés V111.
