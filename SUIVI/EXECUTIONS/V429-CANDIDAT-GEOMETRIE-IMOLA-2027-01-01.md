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


## Addendum V430 — contrôle local de correspondance WGS84 (1 janvier 2027)
- Le GeoJSON source V361 (84 points) et la géométrie Atlas `imola-gp` partagent un référentiel WGS84 cohérent sur les huit premiers points contrôlés, dans le même ordre de parcours.
- Écart point-à-point Haversine : 1,03 à 8,91 m ; moyenne 4,62 m. Le premier point V361 est à 1,43 m du marqueur Finish OSM Atlas.
- Cela valide uniquement un raccord local du premier segment, pas l'intégralité du tour : aucun recalage global, recherche de décalage cyclique ou test de Hausdorff complet n'a encore été fait.
- Données et tests reproductibles : `V430/imola_initial_segment_coordinate_alignment_v430.json`, `V430/test_imola_initial_segment_coordinate_alignment_v430.py`.
- Workflow V396 étendu à V430. CI post-correction en attente au moment du relevé.
- Toujours aucune station T1–T19 ni largeur locale certifiée. Avancement global maintenu à 87 %.


## Validation CI V430
- [V396 Full Calendar Track Geometry — run 53137678022](https://github.com/arnorafter/jeu-f1/actions/runs/53137678022) — success.
- Le run est rattaché au commit de tête contenant V430. Unittest V406/V422/V424/V429/V430/V396/V393/V394/V395, régressions V362/V375 et compileall jusqu'à V430 sont réussis.


## V431 — provenance OSM et continuité topologique du tracé automobile
- Source Atlas `imola-gp` : relation OSM 9291096, version 6, sens antihoraire, boucle fermée, longueur géométrique 4 904,5 m. Le fichier détaille 32 ways ordonnés et leurs nœuds de raccordement.
- Contrôle local du chaînage : les 31 jonctions consécutives utilisent exactement le même nœud OSM ; la dernière way rejoint le nœud initial 4797338707. Aucune géométrie de raccord artificielle n'est nécessaire selon le manifeste source.
- Exclusions maintenues : bypass moto (176764793, 1025616646, 1025616647) et pit lane (196368195). Le nœud 5106325593 est un marqueur de départ exclu en tant que segment, mais reste un nœud de jonction du parcours.
- Important : V431 certifie la provenance et la topologie de la chaîne Atlas, pas sa correspondance géométrique complète avec V361. Aucun recalage global, station T1–T19 ni largeur locale n'est encore établi.
- Artefacts : `V431/imola_osm_relation_provenance_v431.json` et test dédié ; workflow V396 étendu à V431. CI post-V431 à vérifier.
- Avancement global maintenu à 87 % ; aucun changement moteur ou règle.

- Validation CI V431 : [V396 run 53138569454](https://github.com/arnorafter/jeu-f1/actions/runs/53138569454) — success ; tests V406/V422/V424/V429/V430/V431/V396/V393/V394/V395, régressions V362/V375 et compileall jusqu'à V431 réussis.
