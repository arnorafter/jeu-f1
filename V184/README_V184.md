# V184 — récupération des deux circuits historiques

## Géométrie candidate
- Hockenheim : centreline TUMFTM de 914 points, longueur fermée 4 569,202 m, concordant avec le classeur (4 569,2 m).
- Nürburgring : centreline TUMFTM de 1 029 points, longueur fermée 5 144,105 m, concordant avec le classeur (5 144,1 m). Le catalogue TUMFTM l'étiquette DTM : le layout GP 2020 doit être confirmé par GPS.

## Source télémétrique
FastF1 n'a pas pu télécharger les flux historiques lors du run 51157917816 : les endpoints F1 Live Timing renvoyaient des erreurs et le collecteur n'a extrait aucun tour. Cet essai reste archivé comme échec.

La source alternative F1Archive est maintenant interrogée avec succès :
- Hockenheim 2018, qualifications : 680 900 lignes de télémétrie, 34 045 échantillons par pilote, 286 lignes de tours.
- Nürburgring 2020, qualifications : 745 660 lignes, 37 283 échantillons par pilote, 302 lignes de tours.
- Les six pilotes de tête ont chacun un tour précis, non supprimé, sous statut de piste verte.
- Sur le premier tour contrôlé : Hockenheim fournit 533 échantillons car_data et 240 positions ; Nürburgring fournit 741 échantillons car_data et 389 positions.

Le Hockenheim 2018 est préféré au 2019 (qualifications 2019 sous la pluie) pour disposer d'un échantillon de qualification sec. Le layout est le même que celui de 2019 et correspond à la géométrie de référence.

## Traitement en cours
Le collecteur V184 télécharge en mémoire, pour les six tours de chaque circuit, les canaux car_data (vitesse, accélérateur, frein) et les positions GPS séparément. Il détermine l'échelle des coordonnées par comparaison de la longueur GPS brute à la longueur de référence, puis réalise l'alignement rigide exact point-segment.

**Aucun échantillon brut n'est écrit dans le dépôt ou l'artefact GitHub.** Seuls les comptes d'échantillons, rapports de couverture, ratios de longueur et métriques d'alignement sont conservés. Les années 2018 et 2020 restent identifiées séparément des données 2024.

## Sources
- F1Archive Hockenheim 2018 qualifying : https://www.f1archive.org/seasons/2018/german/qualifying?tab=data
- F1Archive Nürburgring 2020 qualifying : https://www.f1archive.org/seasons/2020/eifel/qualifying?tab=data
- F1Archive API reference : https://www.f1archive.org/api/docs/json
- TUMFTM racetrack database : https://github.com/TUMFTM/racetrack-database

F1Archive précise que la disponibilité publique n'autorise pas automatiquement la redistribution ; ce pipeline conserve uniquement des résultats dérivés.

## Gouvernance
Aucun score de pilote du jeu, seconde, coefficient ou paramètre sportif n'est modifié. La caractéristique « Qualifications » du jeu reste hors périmètre.
