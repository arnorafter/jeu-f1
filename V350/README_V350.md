# V350 — sensibilité exploratoire à l'intensité de pluie

V350 poursuit les matrices V346–V349 en isolant un paramètre supplémentaire : l'intensité de pluie. Pour chaque GP et chacun des quatre profils, la simulation compare 0,80× et 1,10× l'intensité nominale à la référence 1,00×.

- 18 GP × 4 profils × 2 niveaux comparés = **144 comparaisons**.
- Distances de course propres à chaque GP, issues de V272.
- Même seed V292 entre niveaux : températures conservées.
- Calendrier des tours pluvieux conservé ; seule l'intensité explicite varie.
- Vent, drainage (0,50), eau initiale et autres paramètres conservés.
- Mesures : eau retenue, eau effective, changement du meilleur composé V46, changement de classement complet des composés et changement des fenêtres candidates V255.
- Le profil « piste en séchage » sert de contrôle sans pluie : le changement d'intensité doit y être nul.

## Limites et garde-fous

Les facteurs 0,80 et 1,10 sont des niveaux de sensibilité, pas des observations météorologiques ni des coefficients validés. V46 reste exploratoire. Aucun paramètre V255, aucune règle de pneus, aucun chrono, aucune usure et aucun moteur de production ne sont modifiés.

## Exécution

`PYTHONPATH=runtime:V350:V348:V347:V346:V344:V343:V272:V116:V115:V255:V132:V114:V292:V91 python -m unittest V350.test_rain_intensity_sensitivity_v350 -v`

`python -m V350.rain_intensity_sensitivity_v350 --output V350/rain_intensity_sensitivity_v350.json`


## Résultat CI — 31 décembre 2026

- Workflow météo [52959724525](https://github.com/arnorafter/jeu-f1/actions/runs/52959724525) terminé avec succès.
- V343 6/6, V344 15/15, V346 6/6, V347 5/5, V348 5/5, V349 5/5, **V350 5/5**, V342 3/3 : **50 tests réussis**.
- Artefact de résultats : [v350-rain-intensity-sensitivity](https://github.com/arnorafter/jeu-f1/actions/runs/52959724525/artifacts/18328410065).

### Résultats agrégés

| Comparaison | Tours | Variation moyenne absolue de l'eau retenue | Tours avec meilleur composé différent | Tours avec ordre complet différent | Tours avec fenêtres V255 différentes |
|---|---:|---:|---:|---:|---:|
| Intensité 0,80× vs 1,00× | 4 392 | 0,047694 | 525 | 1 249 | 490 |
| Intensité 1,10× vs 1,00× | 4 392 | 0,017913 | 179 | 712 | 155 |

Le contrôle « piste en séchage » sans nouvelle pluie ne présente aucune différence de classement de composés ou de fenêtres V255. Les profils avec pluie montrent une sensibilité mesurable, plus forte pour la baisse de 20 % que pour la hausse de 10 %, ce qui correspond à l'amplitude différente des deux perturbations.

Ces chiffres décrivent uniquement la réponse du modèle V46 exploratoire aux entrées contrôlées. Ils ne valident pas les facteurs d'intensité, les coefficients d'eau ou les choix de pneus en production.
