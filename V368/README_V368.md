# V368 — comparaison géométrique croisée Imola : OSM / V361 / FIA

## Objectif

Comparer la boucle voiture OSM assemblée à partir de la relation 9291096 au tracé V361, sans modifier la géométrie source.

## Méthode

- Repartir de l'élément OSM start et suivre uniquement les ways highway=raceway dirigés oneway=yes dans leur sens publié.
- Exiger une boucle fermée, une seule composante principale et l'utilisation de tous les ways de cette composante.
- Projeter les coordonnées OSM WGS84 en UTM 32N pour mesurer la longueur et les segments.
- Calculer la longueur V361 directement à partir de ses coordonnées métriques locales.
- Comparer les deux longueurs à la référence FIA de 4 909 m.
- Comparer les extrémités WGS84 du segment V361 de 427,28 m (documentées en V365) aux nœuds OSM les plus proches.
- Mesurer les variations de cap aux deux raccords du segment OSM le plus long.

## Résultat de l'analyse préparatoire sur l'artefact V367

- OSM : 4 913,461 m pour la boucle principale, 32 ways et 232 positions.
- V361 : 4 907,09 m.
- Référence FIA : 4 909 m.
- Plus long segment OSM : 402,663 m, entre les nœuds 58725903 et 2077556183.
- Écarts entre les extrémités V361 et les nœuds OSM correspondants : 3,21 m et 0,57 m.
- Variations de cap aux raccords OSM : 0,594° et 4,816°.
- Le segment correspond à la liaison après Acque Minerali vers Gresini / l'approche de Variante Alta, et non au Tamburello.

Interprétation : les deux sources encodent une longue corde au même endroit et les directions aux raccords sont cohérentes. Cela soutient fortement une longue portion droite ou faiblement courbe. Aucune source ne place toutefois de point à l'intérieur du segment : la courbure éventuelle au milieu n'est pas certifiée.

## Décision

Conserver V361 sans interpolation ni déplacement de coordonnées. Ne pas transformer la corde en segment plus dense sur la seule base de ce contrôle. La source OSM est un jeu de données cartographique distinct, mais ses tags citent aussi des documents officiels de l'autodrome ; l'indépendance complète de la chaîne amont n'est pas revendiquée.

## Exécution

    PYTHONPATH=V367:V368 python -m unittest discover -s V368 -p 'test_*.py' -v
    python V368/imola_cross_source_geometry_v368.py

Le workflow interroge Overpass en direct, compare à V361 et publie le JSON en artefact Actions. Aucun changement de règle sportive, coefficient, chrono, largeur, moteur physique ou donnée V115.
