# V183 — exposition frein / accélérateur sur neuf circuits

## Objectif
Généraliser à neuf circuits la méthode physique déjà développée et validée dans V145–V147. Le but est de rattacher les mesures de frein et d'accélérateur aux portions réellement parcourues, puis de comparer les pilotes sur des portions communes.

## Sources
- Tours de référence 2024 : artefact brut V180, run GitHub Actions `51137541833`, six tours propres et six pilotes distincts par circuit.
- Géométrie des portions : V132, 18 GP et 1 350 portions successives.
- Centrelines : V141.
- Alignement GPS : V137.
- Projection GPS/portions : V138.
- Chronométrage par distance : V140.
- Interpolation GPS vers `car_data`, exclusion des intervalles lacunaires et partage physique des intervalles : V145.

## Circuits
Australie, Autriche, Espagne/Barcelone, Brésil, Canada, Chine, Japon, Mexique et Austin/COTA. Abu Dhabi, Imola et Zandvoort ne sont pas inclus dans ce lot : la géométrie disponible n'a pas passé les contrôles V182.

## Méthode
- Coordonnées GPS converties en mètres, puis alignées à la centreline avec V137.
- Position GPS interpolée aux instants `car_data` selon V145.
- Les intervalles internes de `car_data` supérieurs à 0,75 s sont exclus.
- Chaque intervalle valide est réparti une seule fois entre les portions physiques traversées, au prorata de la distance parcourue.
- Les temps par portion sont recalés sur la durée officielle du tour, comme dans V147.
- Les expositions frein/throttle sont conservées séparément des chronos ; elles ne sont jamais ajoutées au temps au tour.

## Contrôles
Le rapport doit confirmer, pour chaque tour :
- six pilotes de référence distincts par circuit ;
- conservation du temps alloué ;
- absence de double comptage des portions ;
- erreurs de projection GPS mesurées ;
- couverture commune utilisée pour la comparaison des signatures pilotes.

## Interprétation
Les expositions frein/throttle et les écarts de temps par portion sont des diagnostics descriptifs, pas une preuve causale. Les pilotes 2024 sont uniquement des instruments de mesure ; aucun score des 18 pilotes du jeu, coefficient, règle sportive ou réglage gelé n'est modifié.

## Exécution
Le workflow télécharge l'artefact V180, exécute le pipeline V145/V147 sur les neuf circuits et publie le rapport `multi_circuit_portion_exposure_v183.json` comme artefact GitHub Actions.
