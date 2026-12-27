# V145 — Australie : freinage et traction à partir de car_data

- Source : archive originale `TELEMETRIE_F1_RESULTATS.zip`, séance de qualification Australie 2024.
- Six tours secs strictement identiques aux références GPS V144 : pilotes 1, 55, 11, 16, 4 et 81.
- 284 à 295 mesures car_data originales par tour ; aucun rééchantillonnage ni interpolation des canaux.
- Canaux conservés : date relative, vitesse, frein (0–100), accélérateur (0–100), rapport engagé.
- Intégration trapézoïdale entre mesures ; rattachement temporel aux portions V132 via les projections GPS V144/V138.
- Exposition freinage : temps où brake > 0 et intégrale de pression normalisée.
- Exposition accélérateur : temps à throttle >= 95.
- Proxy traction exploratoire conservé séparément : throttle >= 95 et vitesse < 200 km/h.
- Couverture réelle, trous temporels et nombre de transitions freinage documentés par tour.

Freinage et traction restent des expositions superposées aux quatre portions physiques. Elles ne s'ajoutent pas au chrono du tour et ne modifient aucune vitesse V132, aucun coefficient de production, réglage, règle sportive ou simulation.

## Résultats de validation

GitHub Actions [run 50752499231](https://github.com/arnorafter/jeu-f1/actions/runs/50752499231) : **281 tests réussis**.

Sur les six tours, la couverture car_data intégrée (après exclusion des interruptions supérieures à 0,75 s) se situe entre 97,35 % et 98,59 % de la durée officielle. Une interruption de 1,84 s est exclue sur le tour du pilote 16 ; les autres tours ont chacun une interruption de 1,04 s.

Moyennes par tour : 8,921 s de frein actif ; 53,897 s à accélérateur >=95 ; 3,870 s selon le proxy traction (<200 km/h et accélérateur >=95). Ce sont des expositions observées, pas des pertes chronométriques. La ventilation par catégorie conserve les quatre portions physiques et n'ajoute aucun temps au chrono.


## Correction V271.1 — fiabilité des diagnostics

Le rapprochement des expositions par portion conserve maintenant le numéro du pilote dans le résultat et rejette un mélange de pilotes au sein d'un même tour. La signature dominante n'attribue plus artificiellement le freinage lorsqu'aucune différence n'est mesurée ; les expositions ex æquo sont signalées comme signatures mixtes. Cette correction ne change aucune mesure source, aucun chrono, aucun coefficient ni aucune règle.


## Correction V271.3 — garde contre les trous GPS

L'interpolation de `car_data` vers la position GPS exclut désormais tout échantillon situé dans un intervalle GPS supérieur à 0,75 s ; les intervalles car_data adjacents sont exclus et comptabilisés au lieu d'être interpolés à travers un trou. La couverture réellement allouée est recalculée sur les seuls intervalles géolocalisables.

Conséquence vérifiée sur l'ancien échantillon australien V144 à 150 points : la couverture descend sous le seuil V181 de 94 % (environ 80–88 % selon le tour). Cet échantillon reste un overlay exploratoire, mais il est désormais explicitement marqué `insufficient_for_calibration`. Les données GPS denses V146/V147 et les nouvelles collectes V180 doivent être privilégiées pour toute mesure de calibration. Aucun chrono ni coefficient de production n'est modifié.
