# V182 — contrôle d’échelle GPS et présélection d’alignement

## Résultat principal
L’archive OpenF1 V180 contient des coordonnées `location.x/y` dont la longueur de trajectoire brute est environ dix fois la longueur de référence du classeur géométrique. Sur les 12 circuits et six tours retenus par circuit, le ratio médian GPS brut / longueur centreline est compris entre 9,75810 et 9,91439. La conversion `x/10, y/10` est donc la correction d’échelle soutenue par les données.

## Sources vérifiées
- Archive OpenF1 V180 : workflow 51137541833, artefact `v180-openf1-qualifying-raw`, SHA-256 `ef674f9e218d89845bc9dfd392f3c8ed910c118112145e555044b79fe98e575d`.
- Classeur géométrique : `Calcul_geometrie_portions_18_circuits_v1.xlsx`, SHA-256 `91e1d41b22943d239a314f926a954841c601616e7dce7cc2e75670fe4d0d969e`.
- Onglet `Points géométriques` : 15 901 points sur les 18 circuits ; 9 138 points pour les 12 circuits V180.

## Méthode de présélection
Division des coordonnées x/y par 10 ; rééchantillonnage GPS et centreline fermée en 250 points à distance curviligne égale ; comparaison des deux sens et de tous les décalages cycliques ; ajustement d’une transformation de similarité 2D ; calcul du RMSE et du percentile 95.

Cette méthode est une présélection globale, pas une validation finale. Pas encore de recalage local, de correction par tronçon, d’alignement Z ni de correspondance dynamique temporelle.

## Résultats
- 12 circuits, 72 tours, 72 paires GPS/car_data.
- 8 circuits présentent une médiane RMSE inférieure ou égale à 10 m, mais restent au statut préliminaire.
- 4 circuits demandent une revue prioritaire : Australie (12,73 m), Barcelone (14,04 m), Zandvoort (10,33 m) et Chine (11,50 m).
- Indicateurs par circuit dans `v182_geometry_screening.json`.

## Suite obligatoire
V183 doit améliorer le recalage par correspondance locale (nearest-point/ICP ou DTW contraint), examiner les layouts des quatre circuits en revue et produire un statut par tour. Aucun tour ne doit être accepté sur la seule médiane du circuit.

## Gouvernance
Les pilotes 2024 restent des échantillons de mesure. Aucun score des 18 pilotes du jeu, seconde, classement, coefficient ou règle sportive n’est calculé ou modifié. La caractéristique « Qualifications » reste hors périmètre.
