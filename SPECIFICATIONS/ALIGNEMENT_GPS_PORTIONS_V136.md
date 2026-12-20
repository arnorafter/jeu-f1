# V136 — méthode d'alignement GPS vers portions

## Objectif
Associer les échantillons de position OpenF1 aux points ordonnés du centerline utilisé par les 1 350 portions V132, afin d'attribuer les temps mesurés aux catégories géométriques.

## Sources
- OpenF1 2024 qualifying : `location`, `car_data`, `laps`, `weather`.
- Centerlines TUMFTM `racetrack-database`, commit `e59595d1f3573b30d1ded6a08984935b957688e0`, fichiers Austin.csv, Monza.csv, YasMarina.csv (licence LGPL-3.0).
- Géométrie portionnée V132 : indices de points, catégories, longueurs, rayons.

## Méthode de pilote
1. Choisir les six meilleurs tours propres et secs.
2. Rééchantillonner le chemin GPS en 100 points pour l'ajustement de forme.
3. Aligner le chemin OpenF1 au centerline avec une transformation de similitude 2D et recherche de décalage circulaire, direction et miroir.
4. Utiliser l'offset de la ligne départ/arrivée pour associer le tour aux indices du centerline.
5. Intégrer la vitesse `car_data` entre les horodatages `location` pour estimer la progression le long du tour.
6. Mapper les intervalles temporels aux catégories des portions ; vérifier que chaque point source est attribué une seule fois.
7. Comparer les médianes de vitesse par catégorie sur les six tours. Renormaliser les temps de catégorie sur l'ancre parfaite déjà validée (meilleur tour qualification 2024 −1,000 s) uniquement pour comparer la répartition.

## Résultats de qualité
- Austin/COTA : 1 102 points, RMSE 6,7 m, écart centreline/GeoJSON −0,117 %, accepté pour le pilote.
- Monza : 1 159 points, RMSE 8,55 m, écart −0,048 %, accepté pour le pilote.
- Abu Dhabi : 1 110 points, RMSE 23,27 m, écart +5,029 %, rejeté jusqu'à correction de la géométrie.
- Les séquences de portions commencent avant la ligne départ/arrivée ; le décalage circulaire doit être appliqué. Ne pas traiter la première portion comme si son début était la ligne de départ.

## Conséquence
Les médianes de vitesse par catégorie diffèrent entre COTA et Monza : +20,10 % pour les lignes droites à Monza et +16,99 % pour les virages rapides, mais −8,75 % pour les virages lents. Une seule vitesse globale par catégorie ne suffit pas. Les profils doivent être spécifiques au circuit.

## Garde-fous
- V136 est un audit de recherche uniquement.
- Aucune vitesse V132 n'est remplacée ; aucun coefficient de pénalité ou de réglage n'est modifié.
- Abu Dhabi est rejeté, pas silencieusement utilisé.
- Deux circuits alignés ne valident pas encore la généralisation à 13 circuits.
- La calibration de production reste bloquée jusqu'à alignement des 10 autres circuits bruts et validation croisée sur des circuits laissés de côté.
