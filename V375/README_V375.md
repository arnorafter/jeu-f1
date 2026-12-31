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


## Audit du sens de circulation — 18 circuits vérifiés
Le registre `track_orientation_status_v375.json` contient maintenant les 18 directions officielles et leur preuve. La source F1DB, publiée dans le navigateur de données TracingInsights, documente le champ `direction` pour le layout courant ou le plus récemment utilisé. Les directions ont été croisées avec l'enroulement signé recalculé indépendamment sur les points des géométries V141/V361.

Résultat :
- **14 circuits horaires** : Mexico, Canada, Australie, Silverstone, Monza, Espagne, Autriche, Hockenheim, Nürburgring, Zandvoort, Japon, Belgique, Bahreïn et Chine.
- **4 circuits antihoraires** : Abu Dhabi, Brésil, Imola et États-Unis (COTA).
- **18/18 concordances** : l'enroulement source correspond au sens de course déclaré ; aucun tracé ne doit être inversé.
- Le module d'orientation charge le registre et n'autorise l'ordre de course que si le statut est vérifié et si une URL de preuve est présente.
- Si une future version de géométrie présente un ordre opposé au sens de course, le module sait inverser les points et échanger les largeurs gauche/droite.

Cette validation confirme le sens global et l'ordre des points. Elle ne certifie pas la précision topographique des lignes centrales ni les limites de piste. Pour chaque changement futur de layout ou de source, l'audit doit être refait.

Sources de référence :
- F1DB / TracingInsights — table des circuits, champ `direction` et définition « current or most recently used layout » : https://tracinginsights.com/f1db/circuits
- Fiches détaillées des circuits : https://tracinginsights.com/stats/circuits/
- TUMFTM documente la possibilité de retourner un tracé importé (`flip_imp_track`) ; c'est pourquoi l'ordre des coordonnées a été comparé explicitement à la direction F1DB au lieu d'être supposé : https://github.com/TUMFTM/laptime-simulation
