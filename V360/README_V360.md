# V360 — couverture des géométries sources sur le calendrier officiel

## Objet
V360 compare les identités des 12 lignes centrales V141 à la liste canonique
des 18 GP de V114. Le tableau de correspondance des noms est explicite et
contrôlé ; aucun circuit inconnu n'est rapproché par approximation.

## Résultat attendu sur le dataset V141
- 18 GP officiels.
- 12 lignes centrales source V141, toutes rapprochées individuellement.
- 6 GP sans ligne centrale V141 : Silverstone, Imola, Hockenheim, Nürburgring,
  Belgique et Bahreïn.
- Aucune ligne source non rapprochée.

## Limites
Cette livraison est un inventaire de couverture, pas une calibration physique.
Les longueurs et répartitions V115 restent inchangées et autoritaires pour le
modèle simplifié du jeu. V141 ne remplace pas V115. Les six géométries absentes
ne sont ni générées, ni interpolées, ni devinées. Aucun paramètre de voiture,
vitesse Safety Car, mouvement, règle sportive ou chronométrage n'est calculé.

## Tests
```bash
PYTHONPATH=V360 python -m unittest discover -s V360 -v
```
