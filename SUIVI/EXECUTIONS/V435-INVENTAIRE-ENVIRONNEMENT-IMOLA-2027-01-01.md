# V435 — Inventaire environnemental cartographié Imola — 2027-01-01

## Objectif
Chercher des éléments réels de limites et de sécurité latérale autour du centreline Imola, sans confondre barrières, zones de dégagement et bords de piste.

## Source
- Track Atlas `tobi/track-atlas`, commit `2d396b7b67c3195f4bf2c663615e3b134e0d651a`.
- `tracks/imola/raw/context/surroundings.geojson`, construit à partir des ways OpenStreetMap API 0.6.
- Snapshot OSM : 2026-10-05T06:58:42Z ; accès source 2026-12-24.
- Licence ODbL 1.0, attribution © OpenStreetMap contributors.
- Couverture déclarée par la source : ways OSM intersectant l'emprise, découpés à l'emprise ; les gaps ne sont pas comblés et les multipolygones ne sont pas assemblés.

## Inventaire extrait
- 150 objets classés `barrier` (murs, clôtures, haies, rails, portails, murs de soutènement).
- 14 polygones `runoff` classés sable.
- Aucun objet de type kerb dans cette couche.
- Les objets `barrier` les plus proches sont à 6,840 m du centreline ; 10/150 sont à moins de 10 m et 78/150 à moins de 20 m.
- Les polygones de dégagement sable les plus proches sont à 6,718 m ; 12/14 sont à moins de 10 m et les 14/14 à moins de 20 m.

Distances calculées en projection métrique locale (équirectangulaire autour de 44,34°N / 11,71°E), comme proximité géométrique minimale entre les objets cartographiés et le centreline.

## Interprétation et limites
Ces éléments constituent un inventaire utile des obstacles et de quelques dégagements réellement cartographiés, mais **pas des limites routières** :
- un mur ou une clôture peut être derrière une bande de dégagement, un talus ou une zone spectateur ;
- les polygones sable ne couvrent que les zones présentes dans OSM et ne forment pas une limite continue ;
- la couverture est incomplète par construction ;
- aucune ligne de kerb n'est disponible dans cette couche.

En conséquence, il est interdit d'utiliser ces distances comme demi-largeur de piste ou comme marge latérale. Aucun profil gauche/droite, espace intérieur/extérieur, overlap sûr, réintégration ou duel ne peut être certifié à partir de ces seules données.

## Artefacts
- `V435/imola_mapped_barriers_runoff_v435.geojson` : 164 objets extraits avec IDs OSM, géométries, distances de proximité, source et limites.
- `V435/test_imola_mapped_environment_v435.py` : contrôles de provenance, inventaire et non-surinterprétation.
- Workflow V396 étendu à V435.

## Conclusion
La recherche a trouvé des données cartographiées de barrières et de dégagements, mais pas de bord de chaussée mesuré. Imola reste bloqué pour la latéralité et les duels tant qu'un profil géométrique gauche/droite fiable n'est pas obtenu ou construit à partir d'une source de chaussée certifiable.

Avancement global : 87 % (inchangé). Aucun changement moteur, règles, PR merge ou déploiement.
