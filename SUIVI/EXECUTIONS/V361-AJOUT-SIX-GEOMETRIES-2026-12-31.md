# V361 — ajout des six géométries de circuits — 31 décembre 2026

## Réalisation
- Fusion V360 : PR #206, commit `b7c8a94c361945a65cca29108c35dce3182374ae`.
- Ajout des données V361 : Silverstone 1 178 points, Imola 84, Hockenheim 914, Nürburgring 1 029, Spa/Belgique 1 401, Sakhir/Bahreïn 1 082.
- Audit automatisé : six identités distinctes, provenance et commits obligatoires, coordonnées finies, compteurs, cohérence des largeurs.

## Provenance
- TUMFTM/racetrack-database, commit `e59595d1f3573b30d1ded6a08984935b957688e0` : Hockenheim, Nürburgring, Sakhir, Silverstone, Spa. Licence LGPL-3.0 ; la source attribue les points d'origine à OpenStreetMap.
- often-called-pk/all-f1-tracks-gps, commit `fec8e4b0ea38e180342e675081fdc8e0d8f29ee6` : Imola GeoJSON LineString. Licence de dépôt MIT. Provenance amont des coordonnées non auditée indépendamment ; largeur non disponible.

## Limites
Les géométries sont des données de source, pas une certification topographique ni de la télémétrie de course. Les largeurs manquantes ne sont pas inventées. Aucune valeur n'est injectée dans les profils V115 ; aucun chrono, coefficient, comportement Safety Car, dynamique ou règle sportive n'est modifié.

## Validation
Tests V361 exécutés par le workflow dédié de PR #207 ; statut à confirmer après exécution CI.

## Avancement
87 % conservé, sans augmentation artificielle. Aucun achat, facturation ou déploiement payant.
