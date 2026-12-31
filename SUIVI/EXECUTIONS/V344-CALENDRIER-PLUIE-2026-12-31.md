# Exécution F1 — 31 décembre 2026 — correction du calendrier de pluie V344

## Diagnostic CI
Le workflow a confirmé 6 tests V343 réussis et 3 erreurs parmi les 15 tests V344. Les scénarios explicites de pluie étaient rejetés lorsque le drapeau pluie aléatoire V292 ne correspondait pas au calendrier fourni. Cette validation était incorrecte : V292 doit fournir le contexte climatique, tandis que le scénario V344 explicite doit gouverner ses propres intensités.

## Correction
- `rainfall` est dérivé de l'intensité fournie pour chaque tour.
- `v292_generated_rainfall` conserve le signal V292 séparément pour audit.
- Le test de conflit a été remplacé par un test de priorité du calendrier explicite.
- Aucune règle sportive, aucun coefficient V46 et aucun seuil V255 n'a été changé.

## Commits
- Module : [40e33fe](https://github.com/arnorafter/jeu-f1/commit/40e33feff312adc4f09ff7ae9290064c941e5523)
- Tests : [9666d8a](https://github.com/arnorafter/jeu-f1/commit/9666d8aa18f5ed170bcfe5377ffef71da6f6e3b9)
- Documentation : [7c27b76](https://github.com/arnorafter/jeu-f1/commit/7c27b764d1f504cda49e5726a9cc9c4f70c687ad)

## CI
Run 52957259451 déclenché sur le commit de documentation ; en attente au dernier relevé. Les contrôles V342, V86, V294 et V295/V296 précédents sont verts. Ne pas considérer V344 validé avant la fin du nouveau workflow.
