# V380 — continuité temporelle du mouvement latéral

V380 ajoute un garde-fou entre une proposition de positions latérales
(V377/V379) et son utilisation ultérieure : chaque déplacement entre deux
échantillons est borné par une vitesse latérale maximale fournie explicitement
pour chaque voiture.

## Comportement

- Le premier offset de chaque flux est conservé.
- Pour chaque intervalle, le delta appliqué est limité à
  `vitesse_maximale × durée`.
- Tout écart non réalisable est conservé dans le rapport des violations avec
  le delta demandé, le delta autorisé et le résiduel.
- Les timestamps, distances longitudinales et vitesses V161 restent inchangés.
- La sortie reste compatible avec l'audit géométrique V378.

## Limites

V380 ne définit aucune vitesse latérale de production : les limites sont des
entrées explicites de scénario. Il ne modélise pas l'accélération latérale,
l'orientation de la voiture, les transferts de charge, les limites de piste ou
les contacts. Il ne garantit pas que les conflits géométriques V378 soient
résolus après limitation temporelle ; ils doivent être ré-audités sur la sortie.
Aucun paramètre sportif V374 n'est modifié.

```bash
PYTHONPATH=. python -m unittest V380.test_continuous_lateral_rate_limit_v380 -v
```
