# V379 — résolution latérale géométrique bornée

V379 prolonge V378 : lorsqu'une paire se chevauche longitudinalement et
latéralement, il tente d'écarter les deux voitures dans l'axe latéral signé.
La voiture située au plus petit offset est poussée vers la gauche, l'autre
vers la droite. En cas d'égalité, l'ordre des identifiants assure uniquement
la reproductibilité du calcul.

## Entrées obligatoires

- Longueur et largeur explicites de chaque voiture.
- Budget maximal de déplacement latéral de chaque voiture, par rapport à sa
  position initiale au même instant.
- Éventuellement, des bornes latérales par voiture fournies par l'appelant.

## Résultat

V379 renvoie un nouveau flux V377, le nombre d'échantillons ajustés, le nombre
d'itérations et les conflits qui restent impossibles à résoudre avec les
budgets et bornes fournis. Aucune voiture n'est déplacée dans le flux source.

## Limites

Il s'agit d'une résolution géométrique instantanée, pas d'une trajectoire
physique continue : les ajustements entre deux timestamps ne sont pas encore
lissés ni limités par une vitesse ou accélération. Aucun côté de piste, largeur
ou dimension n'est supposé. Le choix gauche/droite est une convention de
résolution déterministe, pas une décision de course ni une règle FIA.

```bash
PYTHONPATH=. python -m unittest V379.test_lateral_overlap_resolution_v379 -v
```
