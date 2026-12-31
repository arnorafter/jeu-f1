# Architecture V132 — chronos de base par 1 350 portions détaillées

## But
Remplacer la ventilation V130 fondée sur les pourcentages géométriques simplifiés V115 par une ventilation calculée à partir des 1 350 portions successives du classeur `Geometrie_portions_F1_v2_audit_et_segments.xlsx`.

## Source géométrique
18 circuits, 1 350 portions, avec :
- circuit et numéro séquentiel ;
- catégorie géométrique : ligne droite, virage rapide, virage moyen, virage lent ;
- longueur de portion en mètres ;
- rayon médian estimé ;
- indices de points source début et fin.

Le classeur précise que les catégories reposent sur des seuils provisoires de rayon : droit ≥ 500 m, rapide 150–500 m, moyen 60–150 m, lent < 60 m. Elles ne constituent pas des classes de vitesse mesurées.

## Formule
Pour une portion (i) de catégorie (c) :
`t_i_brut = longueur_i / (vitesse_c / 3,6)`

Vitesses de catégorie reprises sans modification du prototype GPS V0 Australie/Zandvoort :
- lent : 139,15 km/h ;
- moyen : 220,0 km/h ;
- rapide : 279,8 km/h ;
- ligne droite : 319,4 km/h.

Les temps bruts sont additionnés, puis multipliés par un facteur de normalisation propre au circuit afin que la somme des 1 350 portions du circuit soit égale exactement à :
`chrono de qualification d'ancrage du GP − 1,000 seconde` : références 2024 pour 16 GP, Q2 historique 2018 pour Hockenheim et Q2 historique 2020 pour Nürburgring.

Cette normalisation conserve l'ancre validée de voiture parfaite ; elle ne prétend pas mesurer directement la vitesse de chaque portion.

## Couches de calcul
1. V132 : temps de base neutre réparti par portion géométrique.
2. V120 : gain/perte moteur et châssis appliqué séparément, sans changement des coefficients figés.
3. Réglages : couche distincte à raccorder à partir des huit paramètres validés.
4. Pilote : couche distincte à raccorder à partir des caractéristiques validées.

Aucune simulation de saison n'est lancée par ces modules.

## Limites explicitement conservées
- Les vitesses par catégorie sont provisoires et proviennent seulement du prototype GPS Australie/Zandvoort.
- Les rayons sont conservés pour une calibration future ; aucune formule rayon→vitesse n'est inventée.
- Freinage et traction sont des expositions superposées, jamais deux segments physiques supplémentaires.
- Abu Dhabi : longueur de centreline +5,029 % vs GeoJSON ; layout à contrôler.
- Zandvoort : +1,350 % ; variante/layout à contrôler.
- Imola : géométrie GeoJSON grossière de 84 points ; pas adaptée à une calibration précise du freinage/courbure.
- Les 18 GP disposent d'une ancre de qualification : 16 références 2024, Hockenheim Q2 2018 et Nürburgring Q2 2020. Ces deux références historiques restent distinctes des 16 références 2024 ; aucune Q3 n'est utilisée.

## API et interface
V133 expose `GET /api/new-game/base-chrono-detailed` en lecture seule. La page Nouvelle partie affiche les 18 circuits ancrés pour l'écurie choisie : chrono de base, gains moteur/châssis V120, chrono après voiture, distances/nombres/temps par catégorie et avertissements de géométrie.

## Validation
GitHub Actions V86 run 50684801729 : 227 tests réussis, commit `10fd646816cca9e274e90a5dca8441ba3b80de57`. Render déploiement `dep-dck4s35t4t2c738tf160` confirmé live sur ce commit.

## Prochaine étape technique
Calibrer les vitesses de catégorie avec les données GPS/télémétriques disponibles sur plusieurs circuits représentatifs. Ne modifier les vitesses, seuils ou règles que si la calibration est démontrée et versionnée. Puis raccorder les couches réglages et pilote sans inventer de conversion en secondes non validée.
