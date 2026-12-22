# V184 — récupération des deux circuits historiques et géométries candidates

## Découverte géométrique
Le dépôt TUMFTM/racetrack-database contient des centres de piste pour Hockenheim et Nürburgring. Les fichiers sources sont intégrés dans ce dossier avec la licence LGPL-3.0 et leur provenance.

| Circuit | Points | Longueur calculée fermée | Longueur du classeur | État |
|---|---:|---:|---:|---|
| Hockenheim | 914 | 4 569,202 m | 4 569,2 m | Candidat, contrôle GPS à faire |
| Nürburgring | 1 029 | 5 144,105 m | 5 144,1 m | Candidat, layout GP à confirmer |

La longueur concorde avec le classeur à moins de 0,01 %. Ce n'est pas une validation GPS : l'alignement spatial et la configuration exacte restent à contrôler. TUMFTM décrit Nürburgring comme circuit DTM dans son catalogue, donc le contrôle contre les tours du GP Eifel 2020 est obligatoire.

## Sources rejetées
- Yas Marina TUMFTM : 5 546,57 m, incompatible avec la configuration actuelle de 5 281 m (ancienne configuration pré-2021).
- Zandvoort TUMFTM : 4 316,48 m, incompatible avec la longueur F1 actuelle de 4 259 m ; le dépôt source le classe DTM.
- Imola : aucun fichier TUMFTM trouvé.

Ces sources ne remplacent pas les géométries rejetées de V182. Aucune n'est acceptée sur la seule base de sa longueur.

## Données télémétriques historiques
V180 ne contient pas Hockenheim ni Nürburgring. Une collecte FastF1 est ajoutée pour :
- Hockenheim — qualifications du GP d'Allemagne 2019.
- Nürburgring — qualifications du GP de l'Eifel 2020.

Le collecteur conserve séparément car_data et position data brutes, sans fusion ni interpolation des bords de tour. Il choisit jusqu'à six tours rapides et précis, puis exporte un manifeste par session. Les deux années restent des échantillons de mesure distincts des pilotes du jeu et de la base 2024 ; leurs résultats ne seront comparés qu'après contrôle qualité.

## Sources et licences
- TUMFTM racetrack-database : https://github.com/TUMFTM/racetrack-database
- Commit : e59595d1f3573b30d1ded6a08984935b957688e0
- Les centres de piste proviennent à l'origine de points GPS OpenStreetMap, lissés par TUMFTM ; les largeurs proviennent d'images satellite. La licence LGPL-3.0 est fournie à côté des CSV.
- FastF1 : https://docs.fastf1.dev/ ; données de chronométrage et télémétrie disponibles à partir de 2018.

## Règles de gouvernance
Aucune note des 18 pilotes du jeu, seconde, formule, coefficient ou paramètre gelé n'est modifié. La caractéristique « Qualifications » du jeu reste hors périmètre.
