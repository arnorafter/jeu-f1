# V441 — correction du test de chargement Imola (1 janvier 2027)

## Diagnostic
Après correction du champ de station dans V394, le chargement Imola fonctionne. Deux workflows de régression ont ensuite révélé une assertion obsolète : le candidat V396 effectivement chargé contient 83 stations uniques, tandis que le test attendait 84.

Erreur GitHub Actions : `AssertionError: 83 != 84` dans `V394/test_track_geometry_loader_v394.py:35`.

## Correction
- Le test V394 verrouille maintenant 83 points et 83 valeurs de largeur QA à droite et à gauche.
- Aucune donnée géométrique V396 n'a été modifiée.
- Le corridor reste provisoire, opt-in uniquement, 4,5 m de chaque côté.
- Aucun seuil de duel, règle sportive, pénalité ou comportement moteur modifié.

## Commit
`cc693c74968335cfca4fdb05eb9a09b8d33c7add`

## Validation
Les workflows V393 et V403 ont reproduit la même assertion avant correction. Les workflows post-correction sont déclenchés ; aucun résultat vert post-correction n'est revendiqué à ce stade.

## Suite
Attendre les workflows post-commit V393/V394/V395, V403 et V396 complets. Le run Abu Dhabi multi-fenêtres précédent est vert, mais V440 pleine boucle et la suite globale restent à confirmer.
