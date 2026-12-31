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
