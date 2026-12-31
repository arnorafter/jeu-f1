# V358 — garde de schéma du dataset de circuits

## Objectif

V357 vérifie déjà les identifiants, compteurs, coordonnées et segments du
dataset V141. V358 ajoute une couche préalable et fail-closed sur les types
JSON des conteneurs et des enregistrements, afin qu'une entrée mal formée
produise une erreur métier explicite plutôt qu'une exception Python incidente.

## Livraison

- racine du dataset obligatoirement objet JSON ;
- liste de circuits non vide ;
- chaque entrée de circuit obligatoirement objet JSON ;
- identité de circuit de type chaîne ;
- conteneur des points obligatoirement liste ;
- délégation des contrôles géométriques à V357, sans duplication de leur logique.

## Limites

V358 ne modifie aucune donnée V141, aucun profil V115, aucune mesure V162,
aucune calibration, règle sportive, chronométrie ou physique Safety Car.
Il ne transforme pas les 12 centerlines V141 en 18 circuits officiels.

## Tests

```bash
PYTHONPATH=V357:V358 python -m unittest discover -s V358 -v
```
