# V378 — vérification des enveloppes de voitures

V378 ajoute un contrôle géométrique instantané des paires de voitures à partir
des sorties synchronisées V377.

Chaque voiture doit recevoir une longueur et une largeur explicites. Le test
compare les enveloppes rectangulaires dans les coordonnées locales de piste :
écart longitudinal inférieur à la demi-somme des longueurs ET écart latéral
inférieur à la demi-somme des largeurs = chevauchement potentiel.

## Limites

- Dimensions fournies par appelant, aucune valeur F1 n'est présumée.
- Distance longitudinale circulaire sur un tour, car le flux V377 ne contient
  pas de compteur de tours. Les voitures en tours différents ne sont donc pas
  distinguées par ce contrôle.
- Contrôle conservateur de chevauchement, pas résolution de collision,
  déformation de carrosserie, dynamique de contact ou validation FIA.
- Le résultat ne signifie pas automatiquement qu'un dépassement est légal.

Exécuter depuis la racine :

```bash
PYTHONPATH=. python -m unittest V378.test_car_envelope_overlap_v378 -v
```
