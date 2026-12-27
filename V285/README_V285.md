# V285 — trois secteurs, chronos intermédiaires et carburant Safety Car

## Secteurs
- Les 1 350 portions ordonnées de V132 sont réparties en trois zones de distance égale par circuit.
- Les temps relatifs sont calculés à partir des vitesses de catégorie V132, déjà explicitement provisoires.
- Les temps S1, S2 et S3 sont ensuite recalés proportionnellement au chrono du tour simulé ; leur somme est exactement égale au temps du tour.
- Les temps cumulés à la fin de S1, S2 et S3 sont fournis.
- La méthode est provisoire : elle ne prétend pas connaître les coordonnées exactes des boucles de chronométrage FIA. Les trois secteurs sont des zones estimées sur la géométrie ordonnée, en attendant les points officiels.
- Couverture géométrique : 18 circuits, même si V267 continue de bloquer Hockenheim et Nürburgring pour les temps de base faute d'ancre chronométrique validée.

## Qualifications
La note pilote validée est branchée dans la fonction build_session_sector_timing_v285 :
- note neutre 75 ;
- 24 points = 0,200 s par tour ;
- effet Q1 et Q2 uniquement ;
- répartition proportionnelle du delta sur les trois secteurs.
Le calcul est disponible, mais le dépôt n'a pas encore de moteur complet de séance Q1/Q2 relié à l'interface et au lancement de saison. Ce module n'invente pas les règles d'élimination ni les tours autorisés.

## Essais libres
V267 transmet maintenant les trois temps de secteur du meilleur tour dans le classement public FP1/FP2/FP3. Le calcul du secteur est une répartition estimée du chrono complet, et non une télémétrie de temps intermédiaires mesurée.

## Carburant et Safety Car
V91/V274 appliquent le facteur Safety Car utilisé par le contrôle physique V40, aussi bien dans la marge de carburant du pilote que dans la prévision de carburant initial. Le test V275 vérifie la consommation de chaque tour sur le registre physique, neutralisations comprises.

Aucune ancienne version n'est supprimée ou remplacée ; V91, V274, V275, V266 et V267 reçoivent des changements additifs.
