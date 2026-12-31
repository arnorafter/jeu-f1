# V378 — audit géométrique des enveloppes de voitures

V378 ajoute un contrôle simultané par paires à partir des flux latéraux V377.
Chaque voiture est représentée, dans les coordonnées locales longitudinales
et latérales du circuit, par une enveloppe rectangulaire. Les longueurs et
largeurs sont obligatoirement fournies par l'appelant, pour les 18 voitures.

Un recouvrement est signalé si, au même instant, l'écart longitudinal circulaire
est inférieur à la demi-somme des longueurs et l'écart latéral inférieur à la
demi-somme des largeurs.

## Limites

Ce test est un écran géométrique Frenet simplifié, pas un solveur de contact :
il ne modélise ni orientation/yaw, ni rotation des enveloppes, ni déformation,
ni dynamique de collision. Les dimensions ne sont pas fixées par V378 et ne
constituent pas des valeurs homologuées. Aucun contrôle de limite de piste
n'est effectué. Aucun véhicule n'est automatiquement déplacé ou pénalisé.

## Test

```bash
PYTHONPATH=. python -m unittest V378.test_vehicle_envelope_overlap_v378 -v
```
