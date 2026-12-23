# V186 — correction du diagnostic de disponibilité des sources de freinage (2026-12-23)

## Correction importante

Le diagnostic précédent affirmait que les flux car_data bruts des 18 tours de référence de Bahreïn, Silverstone et Spa étaient absents. Cette affirmation était erronée.

Le classeur source `OpenF1_4_GP_2024_telemetrie.xlsx` contient bien les feuilles de télémétrie détaillée :
- `Bahrain_Q_car_data` (350 481 lignes), `Bahrain_Q_GPS` (356 381 lignes)
- `Silverstone_Q_car_data` (385 581 lignes), `Silverstone_Q_GPS` (393 301 lignes)
- `Spa_Q_car_data` (349 981 lignes), `Spa_Q_GPS` (361 261 lignes)

Les feuilles `*_Q_tours` contiennent les temps de départ, durées et identifiants des 18 tours sélectionnés dans V176. Les données brutes sont donc disponibles dans le classeur, même si les exports ZIP V180 ne les contenaient pas.

## Vérification effectuée

- Ouverture du classeur avec lecture seule et inventaire des feuilles et dimensions.
- Vérification des colonnes car_data : date, session_key, vitesse, frein, accélérateur, numéro pilote (ordre des colonnes variable selon le circuit).
- Vérification des 18 couples pilote/tour et de leurs dates/durées à partir des feuilles `*_Q_tours`.
- Extraction indépendante des lignes car_data pour les six tours de Bahreïn : nombres de lignes retrouvées respectivement 335, 344, 344, 347, 349 et 344, conformes aux nombres d'échantillons consignés dans V176.
- Les extractions Silverstone et Spa restent à exécuter dans le pipeline de reproduction complet ; aucune validation chiffrée nouvelle n'est revendiquée ici.

## Conséquence sur le statut

Le blocage « données brutes historiques absentes » est levé : les données nécessaires existent dans le classeur source. En revanche, la caractéristique « performance freinage » n'est toujours pas validée tant que le pipeline n'a pas reproduit, à partir de ces flux, les fenêtres temporelles, le signal de décélération, le seuil historique du 75e percentile (22,222222 m/s²) et les distances fort/moyen.

Le seuil de séparation reste inchangé à 22,222222 m/s². Les essais de bornes 20 et 21 m/s² restent des diagnostics non retenus. Aucun coefficient V4, note pilote, règle sportive ou paramètre pneus/trafic n'est modifié.

## Prochaine étape obligatoire

Rejouer les 18 tours exacts de V176 depuis les six feuilles brutes du classeur, reproduire le calcul de décélération et le classement moyen/fort, puis comparer aux agrégats V177 (4 364,274 m fort ; 8 380,120 m moyen). Si la reproduction ne converge pas, isoler les écarts par tour et intervalle avant toute modification du code.