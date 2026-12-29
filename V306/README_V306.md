# V306 — validated six-feature driver data

- 18 drivers × 6 direct ratings (FP, FM, VR, VL, AP, AM) are recorded in
  `driver_chronometric_data_v306.py`.
- The exact V4 coefficients are retained from V183's traceability document.
- This is a data-integration milestone, not a lap-time calculation release.
- The V183 note explicitly flags circuit exposures as partly estimated and
  does not establish a validated neutral baseline/formula for the 18-GP run.
  Therefore this version validates the matrix and coefficients without
  inventing exposure values or publishing fabricated 324 driver/GP results.
- Existing general 12-feature profiles, car/chassis data, setup rules, tyres,
  race rules, and Q1/Q2-only qualification flow are untouched.
- No Q3 is introduced.

## Reproductibilité

La validation automatisée est exécutée par GitHub Actions sur chaque modification de `V306/**` :

```bash
python -m unittest V306/test_driver_chronometric_data_v306.py -v
```

Le contrôle porte sur l'intégrité de la matrice et l'exactitude des coefficients ; il ne constitue pas une validation des chronos de course.

## Raccordement télémétrique — audit des sources V183

Le rapport V183 retrouvé sur la branche `v183-nine-circuit-portion-exposure` couvre neuf circuits (Australie, Autriche, Espagne/Barcelone, Brésil, Canada, Chine, Japon, Mexique et Austin/COTA), 54 tours et 698 portions physiques. Il indique une couverture minimale de 97,3487 % et la conservation du temps sur les 54 tours.

V183 exclut explicitement Abu Dhabi, Imola et Zandvoort pour défauts de géométrie V182. Ses expositions frein/accélérateur sont des diagnostics descriptifs et ne sont pas des gains chronométriques causaux. Elles ne peuvent donc pas être utilisées comme exposition officielle des 18 GP ni injectées directement dans les six notes.

Le dépôt contient par ailleurs la géométrie V132 des 18 GP (1 350 portions). Le raccordement restant consiste à retrouver/valider la télémétrie exploitable pour les neuf autres circuits et la méthode d'exposition correspondante, puis à reproduire le calcul de gains sans modifier les coefficients V4.

## V307 — inventaire empirique des 18 circuits

La source `Calibration_empirique_F1_donnees_reelles_v2.xlsx` a été retrouvée dans la bibliothèque et relue. Elle distingue exactement **13 circuits avec télémétrie brute**, **3 avec indicateurs agrégés seulement** (Bahreïn, Silverstone, Spa/Belgique) et **2 sans télémétrie continue** (Hockenheim, Nürburgring). V307 reprend les pourcentages source sans imputation et garde séparés les estimations géométriques. Les champs de distance freinée / pleine charge restent nuls pour les trois agrégats ; toutes les mesures télémétriques restent nulles pour Hockenheim et Nürburgring.

Cette table décrit la sollicitation des circuits. Elle ne constitue pas un calcul causal des secondes par point de note pilote et ne modifie pas les coefficients V4. Les neuf circuits du rapport V183 restent le sous-ensemble dont la projection GPS/portions a été contrôlée plus finement.


### Complément V307 — volumes et intensité télémétriques

Le module V307 expose désormais, pour les 16 circuits disposant d'indicateurs télémétriques, le nombre exact d'échantillons valides, la vitesse moyenne et le temps moyen estimé sous frein actif par tour, en plus des parts frein/pleine charge. Les valeurs sont reprises de l'onglet « Télémétrie 16 circuits » du classeur source. Hockenheim et Nürburgring n'ont volontairement aucun de ces champs. Les tests contrôlent la présence des mesures sur 16 circuits et leur absence sur les deux circuits géométriques seuls.

La méthode source définit frein actif par `brake > 0`, avec filtrage vitesse/régime et intervalle d'échantillonnage de 0,15 à 0,40 s. Ces statistiques proviennent des qualifications 2024 : elles caractérisent la sollicitation, pas une attribution causale aux notes de pilotage.


### V308 — inventaire catégoriel des portions des 18 GP

Source : classeur `Referentiel_complet_categorisation_portions_18_circuits_F1.xlsx`, onglet « Toutes les portions », croisé avec « Vue d'ensemble » et « Légende catégories ». V308 reprend les nombres de portions classées par catégorie dominante pour chacun des 18 GP du championnat. Monaco historique (optionnel) est exclu.

**Limite importante :** ces comptes sont des nombres de portions, pas des distances, durées, rayons ou vitesses mesurés. Les catégories restent « Qualitatif – à mesurer » dans le référentiel. V308 constitue donc une cartographie descriptive et un contrôle de couverture, pas une exposition physique pondérée. Elle ne modifie ni les coefficients V4, ni les notes pilotes, ni les chronos officiels. Les tests V308 sont intégrés au workflow CI.


### V309 — rapprochement des sources pour les 18 GP

V309 relie les 18 entrées empiriques V307 aux 18 fiches de portions qualitatives V308 par une correspondance univoque des noms de GP. Le résultat conserve dans chaque ligne la classe de télémétrie, les champs réellement présents, et les comptes catégoriels de portions. Les valeurs absentes restent nulles ; les portions qualitatives ne sont jamais converties en distances, durées ou secondes par point.

Le contrôle V309 vérifie la couverture exacte des 18 GP, l'absence de doublons dans le rapprochement et la non-imputation des champs manquants pour les GP géométriques seuls et les données agrégées. Il constitue un socle de traçabilité unifié, pas encore le calcul chronométrique pilote×GP. Les notes pilotes et coefficients V4 restent inchangés.


### V310 — matrice six caractéristiques × 18 GP

V310 raccorde la matrice géométrique candidate des six caractéristiques V174 aux indicateurs empiriques V307 pour les 18 GP. Chaque ligne conserve séparément les six longueurs géométriques candidates, leur statut non validé, et la classe/champs de télémétrie réellement disponibles. Les deux sources ne sont ni fusionnées en un indicateur unique, ni converties en secondes.

Le module valide la correspondance bijective des 18 GP, la présence des six caractéristiques et l'absence d'imputation des distances télémétriques pour les données agrégées ou géométriques seules. Il ne calcule aucun delta pilote ni aucun nouveau coefficient. Les coefficients V4 et les six notes validées restent intacts.


V310 est couvert par le workflow CI : `python -m unittest V310/test_six_feature_geometry_telemetry_crosswalk_v310.py -v`.

V310 test correction: the GP-key assertion now checks the unique 18-GP mapping directly.


### V311 — réconciliation V177 / V178 / V183

V311 formalise le contrat large V178 pour comparer les six caractéristiques et conserve les sorties V177/V178/V183 comme données historiques distinctes. Sur Canada, Japon et Autriche, 18 comparaisons V178↔V183 broad sont enregistrées avec delta en mètres et statut. Les écarts restent visibles ; V183 n'est pas promu tant que les volumes ne sont pas reproduits par replay des intervalles bruts. Le seuil de freinage 22,222222 m/s², les coefficients V4 et les notes pilotes ne changent pas. Voir `V311/README_V311.md`.


### V312 — diagnostic numérique V178 / V183

V312 compare exactement les 18 cellules des trois GP communs. Découverte : dans V183, les 12 cellules freinage/virages sont identiques entre strict et broad ; seules les six cellules d'accélération changent. Pourtant, V178 et V183 broad divergent aussi sur freinage et virages. Les seuils d'accélération ne suffisent donc pas à expliquer l'écart global. Le générateur V178 d'origine n'est pas conservé dans l'arborescence : seul son JSON de résultats et son validateur sont présents. Aucun résultat n'est promu et aucun paramètre du jeu n'est modifié. Détails : `V312/README_V312.md`.
