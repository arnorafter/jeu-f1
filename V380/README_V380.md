# V380 — suivi latéral continu borné

V380 transforme une solution géométrique désirée (par exemple issue de V379)
en une trajectoire latérale échantillonnée qui respecte, à chaque pas de temps,
une vitesse latérale et une accélération latérale maximales fournies par
l'appelant pour chacune des 18 voitures.

Le contrôleur utilise une vitesse cible tenant compte de la distance restante
(`sqrt(2 * a * erreur)`), limite la variation de vitesse par `a_max * dt`,
limite la vitesse absolue et évite de franchir la cible au dernier pas.

## Entrées

- Flux source V377 et flux latéral désiré V377 avec horodatages identiques.
- Vitesse latérale maximale explicite par voiture.
- Accélération latérale maximale explicite par voiture.
- Vitesse latérale initiale facultative par voiture (zéro par défaut).

## Limites

Il s'agit d'un contrôleur latéral 1D en coordonnées Frenet simplifiées. Il ne
modélise pas les transferts de charge, l'adhérence, la courbure, le lacet, ni
les couplages avec la vitesse longitudinale. Les limites fournies sont des
paramètres de scénario et ne sont pas des valeurs F1 homologuées. Le résultat
peut ne pas atteindre la solution désirée dans le temps disponible ; l'écart
maximal est exposé dans la sortie. Une validation V378 reste nécessaire pour
auditer les chevauchements réellement restants.

```bash
PYTHONPATH=. python -m unittest V380.test_continuous_lateral_motion_v380 -v
```
