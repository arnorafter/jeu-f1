# V375 — géométrie de piste et latéralité signée

## Objectif
V375 fournit le référentiel géométrique nécessaire à V374. Il projette une position XY sur une ligne centrale fermée, calcule la distance curviligne, l'écart latéral signé et le sens local du virage.

## Convention commune avec V374
- lateral_offset_m > 0 : à droite dans le sens de circulation.
- lateral_offset_m < 0 : à gauche dans le sens de circulation.
- projection_error_m : distance absolue à la ligne centrale, toujours non négative.
- circuit_distance_m : distance curviligne sur un tour, ramenée dans [0, longueur).

Le sens du virage est estimé par le changement d'orientation de la tangente locale, avec un seuil explicite pour distinguer les portions droites. Le résultat peut être LEFT, RIGHT ou STRAIGHT.

## Source V141 auditée
Le catalogue V141/tumftm_track_centerlines_v141.json contient 12 tracés externes attribués à TUMFTM / OpenStreetMap. Ils restent des lignes centrales de référence, pas des limites de piste et pas les 18 circuits officiels du jeu. V375 ne les renomme pas et ne prétend pas combler les six autres circuits.

Le chargement vérifie le fournisseur déclaré, le nombre de tracés et le nombre de points. La fonction d'audit compare les noms exacts uniquement : les alias doivent être validés explicitement.

## Limites de cette première livraison
- Pas de largeur de piste ni de bordure déduite d'une ligne centrale.
- Pas de trajectoire latérale dynamique des voitures encore : V375 fournit le référentiel et les opérations de projection.
- Pas d'engagement longitudinal avant le point de corde : cette preuve reste à fournir par le producteur de mouvement/runtime.
- Les tracés externes doivent être contrôlés quant au sens de circulation, à la fermeture et à l'alignement avec les layouts réellement joués avant activation en course.

## Tests
PYTHONPATH=V375 python -m unittest discover -s V375 -p 'test_*.py' -v
