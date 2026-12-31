# V375 — géométrie de piste et latéralité signée

## Objectif
V375 fournit le référentiel géométrique nécessaire à V374. Il projette une position XY sur une ligne centrale fermée, calcule la distance curviligne, l'écart latéral signé et le sens local du virage.

## Convention commune avec V374
- lateral_offset_m > 0 : à droite dans le sens de circulation.
- lateral_offset_m < 0 : à gauche dans le sens de circulation.
- projection_error_m : distance absolue à la ligne centrale, toujours non négative.
- circuit_distance_m : distance curviligne sur un tour, ramenée dans [0, longueur).

Le sens du virage est estimé par le changement d'orientation de la tangente locale, avec un seuil explicite pour distinguer les portions droites. Le résultat peut être LEFT, RIGHT ou STRAIGHT.

## Couverture géométrique des 18 GP
Le dépôt dispose déjà de 12 lignes centrales dans V141 et de six ajouts dans V361. V375 les assemble via la correspondance explicite V360 et réutilise la fermeture de calendrier V362 : les 18 GP ont donc une ligne centrale source. Le test V375 charge les deux fichiers réels et vérifie le total 12 + 6 = 18.

- Les 12 tracés V141 proviennent du catalogue TUMFTM / OpenStreetMap.
- Les six ajouts V361 sont Hockenheim, Nürburgring, Bahreïn, Silverstone, Belgique et Imola.
- Cinq des six ajouts V361 disposent d'un profil de largeur gauche/droite par point.
- Imola ne dispose pas de largeur validée : le champ reste absent.
- Les 12 tracés V141 ne disposent pas de profil de largeur dans ces données.

Cette couverture ne transforme pas les 18 sources en relevés topographiques certifiés. Les alias et identités de circuits sont ceux du crosswalk V360/V362, pas des rapprochements devinés par V375.

## Limites avant activation en course
- Les largeurs ne sont disponibles que sur cinq circuits V361 ; elles ne doivent pas être extrapolées aux autres.
- Les points sont fournis dans l'ordre de la source. Le sens de circulation de chaque layout doit être vérifié contre le sens réellement utilisé dans le jeu avant de considérer le signe gauche/droite comme certifié.
- V375 fournit le référentiel et les opérations de projection ; il ne crée pas encore de trajectoire latérale dynamique dans V161.
- L'engagement longitudinal avant le point de corde reste à fournir par le producteur de mouvement/runtime.
- La ligne centrale ne doit pas être utilisée comme limite de piste.

## Tests
PYTHONPATH=V375:V362:V360:V357 python -m unittest discover -s V375 -p 'test_*.py' -v


## Génération de position latérale (complément V375)
Le module `lateral_path_v375.py` transforme une distance curviligne et un offset signé en position XY. Il accepte également un profil de commandes latérales par points de contrôle, interpolé linéairement et avec raccord cyclique au passage de la ligne de départ/arrivée.

- Les offsets sont des entrées explicites du runtime ; V375 ne choisit pas encore la trajectoire de course.
- Le signe reste positif à droite et négatif à gauche, selon l'ordre des points source.
- Le contrôle de largeur retourne `UNKNOWN_NO_SOURCE_WIDTHS` si la source ne fournit aucune largeur.
- Lorsque des largeurs existent, le contrôle utilise le profil source aligné sur l'index de segment projeté. Ce contrôle reste un garde-fou géométrique, pas une homologation des limites de piste.
- Les points de contrôle sont cycliques sur un tour ; une seule commande produit un offset constant.

La chaîne n'est pas encore branchée au solveur V161 ni au flux V165/V158/V157/V92. Le sens de circulation des lignes sources doit toujours être certifié avant usage de la latéralité en règles de course.

Tests V375 : 19 tests unitaires passent sur GitHub Actions ; compilation Python réussie.


## Audit du sens de circulation — 18 circuits
Le contrôle géométrique V375 calcule désormais le sens d'enroulement (horaire/antihoraire) des points sources pour les 18 tracés. Ce résultat décrit uniquement l'ordre des coordonnées dans le fichier : il ne prouve pas le sens de course officiel.

Constat sur les sources examinées : ni le catalogue V141 ni le paquet V361 ne déclarent explicitement si l'ordre des points suit le sens de course ou lui est opposé. Le dépôt TUMFTM documente la possibilité de retourner un tracé importé (`flip_imp_track`) pour inverser son sens ; cela confirme qu'on ne peut pas déduire le sens de course du seul ordre de points. La source Imola a elle aussi besoin d'une comparaison indépendante à son tracé de course.

En conséquence :
- les 18 circuits reçoivent un diagnostic de winding, mais restent `UNVERIFIED` pour le sens de course ;
- V375 bloque l'utilisation d'une orientation de course tant qu'un enregistrement explicite et une preuve ne sont pas fournis ;
- si l'ordre source est opposé au sens de course, le module inverse les points et échange correctement les largeurs gauche/droite ;
- aucun sens horaire/antihoraire n'est inventé à partir du winding.

Référence technique sur le workflow TUMFTM et l'option d'inversion : https://github.com/TUMFTM/laptime-simulation (documentation et `flip_imp_track` dans `main_opt_raceline.py`).
