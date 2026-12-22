# V184 — récupération des deux circuits historiques

## Géométrie candidate
- Hockenheim : centreline TUMFTM de 914 points, longueur fermée 4 569,202 m, concordant avec le classeur (4 569,2 m).
- Nürburgring : centreline TUMFTM de 1 029 points, longueur fermée 5 144,105 m, concordant avec le classeur (5 144,1 m). Le catalogue TUMFTM l'étiquette DTM : le layout GP 2020 doit être confirmé par GPS.

## Source télémétrique de remplacement
FastF1 n'a pas pu télécharger les flux historiques lors du run 51157917816 : les endpoints F1 Live Timing renvoient des erreurs et le collecteur n'a extrait aucun tour. Ce résultat est conservé comme échec, pas comme validation.

Une source alternative a été identifiée : F1Archive, qui expose une API publique en lecture seule et documente les flux de télémétrie originaux. Les pages de disponibilité indiquent :
- Hockenheim 2018, qualifications : 680 900 lignes de télémétrie, 34 045 échantillons par pilote.
- Nürburgring 2020, qualifications : 745 660 lignes, 37 283 échantillons par pilote.

Le Hockenheim 2018 est préféré au 2019 (qualifications 2019 sous la pluie) pour disposer d'un échantillon de qualification sec. Le layout est le même que celui de 2019 et correspond à la géométrie de référence.

## Précaution sur les données
F1Archive précise que la disponibilité publique n'autorise pas automatiquement la redistribution. Le diagnostic et les prochains traitements ne conservent que les résultats dérivés, les schémas et les contrôles de qualité ; aucun flux brut n'est commité ni téléversé dans les artefacts GitHub.

## Étape en cours
Le diagnostic V184 interroge les métadonnées, la disponibilité, les tours et les résultats des deux sessions. Après confirmation des champs, le collecteur séparera les échantillons car_data et position à partir des endpoints dédiés, puis produira uniquement les indicateurs de qualité et d'alignement.

## Gouvernance
Aucun score de pilote du jeu, seconde, coefficient ou paramètre sportif n'est modifié. La caractéristique « Qualifications » du jeu reste hors périmètre.
