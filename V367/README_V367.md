# V367 — extraction des membres de la relation OSM d'Imola

Date : 31/12/2026
Relation cible : https://www.openstreetmap.org/relation/9291096
Base de travail : main, commit 7743b896060739e9b52e06ad72f7c2657bff764c.

## Objectif

Obtenir la géométrie réellement publiée par OpenStreetMap pour la relation de l'autodrome, sans prendre une tribune, une route d'accès ou la pit lane pour la ligne centrale du tour.

## Méthode

- Télécharger la relation et ses dépendances géométriques via Overpass.
- Conserver la liste ordonnée des membres, leurs rôles, tags, IDs et ordre de nœuds.
- Distinguer les ways highway=raceway ayant le rôle pit_lane des autres candidats.
- Exporter les coordonnées longitude/latitude d'origine, sans projection, lissage ou interpolation.
- Calculer les composantes de connectivité des ways candidates à partir de leurs nœuds terminaux.
- Ne pas déclarer la géométrie correcte uniquement parce qu'elle porte le tag highway=raceway : une comparaison cartographique indépendante reste obligatoire.

## Exécution

    PYTHONPATH=V367 python -m unittest discover -s V367 -p 'test_*.py' -v
    python V367/imola_relation_extract_v367.py --output V367/imola_relation_audit_v367.json

Le workflow GitHub Actions récupère la relation en direct, exécute les tests et publie le JSON complet en artefact. Si Overpass est indisponible, le job échoue sans substituer de données inventées.

## Règles de non-régression

Aucune modification de V361, V365, V115, chronos, largeurs, coefficients, physique, pneus ou règles sportives. Aucun resampling ni déplacement de point. L'audit ne peut produire qu'un candidat à examiner, pas une nouvelle géométrie validée automatiquement.


## Résultat de l'extraction live — 31/12/2026

GitHub Actions run 53001786917 a réussi : tests de fixture, extraction Overpass et artefact JSON publiés. Artefact : `v367-imola-osm-relation-audit`.

Inventaire réel de la relation 9291096 :
- 37 membres : 1 nœud de départ et 36 ways.
- 32 ways highway=raceway constituent la boucle principale ; leurs extrémités forment une seule composante fermée avec degré 2 à chaque jonction.
- 3 ways nommés Variante Bassa constituent une seconde composante distincte, non raccordée à la boucle principale dans la relation actuelle. Ils ne sont pas inclus dans le tour principal.
- 1 way Pit Lane (196368195), explicitement en rôle pit_lane, est isolé et exclu du tour.
- La boucle principale contient 232 positions et mesure environ 4 913,46 m en projection UTM 32N.

Le relevé initial Overpass utilisait `out body` et ne conservait pas version/timestamp de la relation. Le correctif passe à `out meta` pour archiver aussi les métadonnées ; un nouveau run CI doit confirmer ce correctif.

La géométrie demeure un candidat OSM à comparer au tracé V361 et à la carte FIA ; ce résultat n'autorise aucune substitution automatique.
