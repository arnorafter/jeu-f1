# V429 — candidat géométrique externe Imola, configuration voiture

Date : 2027-01-01

## Découverte
RaceTrack Atlas publie un jeu de géométries dérivées d'OpenStreetMap, sous ODbL 1.0. Sa fiche Imola distingue explicitement le parcours Grand Prix automobile de la variante moto Variante Bassa et représente la pit lane séparément.

- Dataset : https://racetrackatlas.com/assets/circuits/geometry.json
- Fiche : https://racetrackatlas.com/en/tracks/autodromo-imola/
- Layout ID : `imola-gp`
- Relation OSM : `9291096`
- Way de course référencé : `1025616648`
- Way pit lane séparé : `196368195`
- Membres exclus explicitement pour le bypass moto : `176764793`, `1025616646`, `1025616647`.

## Contrôle de longueur
- Longueur FIA 2025 : 4 909 m.
- Géométrie candidate RaceTrack Atlas : 4 904,5 m, soit -4,5 m (-0,0917 %).
- Ligne V361 existante : 4 907,091 m, soit -1,909 m (-0,0389 %).

Les deux passent un simple contrôle global à 0,1 %. V361 est plus proche en longueur, mais la longueur ne suffit pas à valider la forme ; la candidate Atlas fournit un référentiel OSM indépendant de configuration voiture avec segmentation de membres documentée. Il faut maintenant faire le recalage spatial et non choisir sur le seul écart de longueur.

## Ce qui n'est pas encore validé
Aucune correspondance spatiale avec V361/V406 n'a encore été calculée dans cette version. Le travail a été rangé sous V429 car le numéro V428 était déjà utilisé par l'audit Abu Dhabi multi-fenêtres. Les stations T1–T19 ne sont pas localisées. Aucun profil gauche/droite par station n'est établi. Aucun bord de piste, espace latéral ou dépassement n'est certifié.

## Licence
Les données Atlas sont annoncées ODbL 1.0 et dérivées d'OSM. Toute redistribution de données dérivées devra respecter attribution et obligations de partage à l'identique applicables. Aucun jeu de coordonnées n'est copié dans ce commit.

## CI
Le workflow V396 inclut maintenant V429 dans les chemins de déclenchement, unittest et compileall. Le commit de workflow est `c3a97723f250a521805ede6c140194125e2aa3cb`. Au relevé, aucun run correspondant n'était encore retourné : validation CI en attente.

## Conclusion
V429 identifie un candidat de référence utile, sans le promouvoir. Prochaine étape : obtenir les coordonnées complètes et membres OSM, reprojeter en métrique, comparer forme/direction/stationnement aux traces du jeu, puis vérifier les repères FIA S1/S2/DRS. Les bords de piste restent une recherche séparée. Avancement global maintenu à 87 %.
