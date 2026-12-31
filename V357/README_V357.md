# V357 — audit d'intégrité des géométries de circuit

## Constat source

V141 embarque 12 lignes centrales issues de TUMFTM/racetrack-database,
avec coordonnées annoncées en mètres, identifiant de commit source et licence.
V115 conserve séparément 18 longueurs et répartitions simplifiées provenant du
classeur de calibration. Ces deux jeux de données ont des périmètres différents.

## Livraison

V357 vérifie, pour chaque tracé V141 :
- cohérence entre `track_count` et la liste ;
- identité de circuit non vide et unique ;
- nombre de points conforme à `point_count` ;
- coordonnées 2D numériques et finies ;
- absence de segments de longueur nulle ;
- longueur de polyligne calculée comme diagnostic de source.

Six tests utilisent le véritable fichier V141.

## Limites

Ce contrôle n'est pas une certification topographique. La longueur calculée
depuis la polyligne ne remplace pas la longueur V115 et ne déclenche aucun
recalibrage. Il ne crée ni vitesse, accélération, adhérence, télémétrie,
position Safety Car, règle de neutralisation ou procédure de relance.

Les profils V162 restent des enveloppes géométriques modélisées à partir de
paramètres explicitement fournis ; V357 ne les transforme pas en mesures
empiriques ou en paramètres validés du jeu.

## Tests

```bash
PYTHONPATH=V357 python -m unittest discover -s V357 -v
```
