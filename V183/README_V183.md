# V183 — exposition frein / accélérateur sur neuf circuits

## Objectif
Généraliser à neuf circuits la méthode physique déjà développée et validée dans V145–V147. Le but est de rattacher les mesures de frein et d'accélérateur aux portions réellement parcourues, puis de comparer les pilotes de référence sur des portions communes.

## Sources
- Tours de référence 2024 : artefact brut V180, run GitHub Actions `51137541833`, six tours propres et six pilotes distincts par circuit.
- Géométrie des portions : V132, 18 GP et 1 350 portions successives.
- Centrelines : V141.
- Alignement GPS : V137.
- Projection GPS/portions : V138.
- Chronométrage par distance : V140.
- Interpolation GPS vers `car_data`, exclusion des intervalles lacunaires et partage physique des intervalles : V145.

## Circuits et résultat
Australie, Autriche, Espagne/Barcelone, Brésil, Canada, Chine, Japon, Mexique et Austin/COTA.

- **9 circuits, 54 tours, 698 portions physiques**.
- Six pilotes de référence distincts par circuit.
- Temps alloué conservé sur les 54 tours ; aucune portion physique comptée deux fois.
- Couverture télémétrique après exclusions : minimum 97,3 % de la durée officielle d'un tour.
- Erreur moyenne de projection par tour : maximum 5,96 m. Quelques points isolés ont une erreur maximale plus élevée (jusqu'à 39,27 m à Barcelone) ; ils sont conservés dans le rapport détaillé et ne masquent pas la faible erreur moyenne.
- Un échantillon pédale invalide à 104 % a été exclu au Canada ; aucune valeur n'a été plafonnée ou corrigée artificiellement.

Abu Dhabi, Imola et Zandvoort ne sont pas inclus dans ce lot : la géométrie disponible n'a pas passé les contrôles V182.

## Méthode
- Coordonnées GPS converties en mètres, puis alignées à la centreline avec V137.
- Position GPS interpolée aux instants `car_data` selon V145.
- Les intervalles internes de `car_data` supérieurs à 0,75 s sont exclus.
- Chaque intervalle valide est réparti une seule fois entre les portions physiques traversées, au prorata de la distance parcourue.
- Les temps par portion sont recalés sur la durée officielle du tour, comme dans V147.
- Les expositions frein/throttle sont conservées séparément des chronos ; elles ne sont jamais ajoutées au temps au tour.

## Lecture du rapport
Le rapport complet par circuit, tour et portion est conservé dans l'artefact GitHub Actions `v183-nine-circuit-portion-exposure` (7 jours) et dans le dépôt sous forme compressée : `multi_circuit_portion_exposure_v183.json.gz`. Le fichier `multi_circuit_portion_exposure_summary_v183.json` fournit la synthèse lisible sans les milliers de lignes de détail.
- temps passé, temps frein actif, intégrale accélérateur, temps à faible accélérateur et vitesse moyenne ;
- temps de passage par portion, comparé entre les six pilotes de référence ;
- erreurs de projection, couverture, intervalles exclus et contrôle de conservation du temps.

Les champs `category_exposure_totals_six_laps` sont des **totaux sur les six tours** du circuit, pas des moyennes par tour.

## Interprétation et gouvernance
Les expositions frein/throttle et les écarts de temps par portion sont des diagnostics descriptifs, pas une preuve causale. Les pilotes 2024 sont uniquement des instruments de mesure ; aucun score des 18 pilotes du jeu, coefficient, règle sportive ou réglage gelé n'est modifié. Cette livraison constitue la base physique multi-circuit ; elle ne prétend pas encore finaliser les six gains chronométriques directs.

## Exécution
Le workflow télécharge l'artefact V180, exécute le pipeline V145/V147 sur les neuf circuits, publie le rapport comme artefact GitHub Actions et le commit dans cette branche.
