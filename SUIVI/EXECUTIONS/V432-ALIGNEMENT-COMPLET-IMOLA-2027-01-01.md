# V432 — Alignement géométrique complet d'Imola — 2027-01-01

## Objectif
Comparer sur toute la boucle le centreline GPS V361 (84 points) avec une source géométrique indépendante et plus dense, Track Atlas / OpenStreetMap (325 points), sans translation, rotation, mise à l'échelle ni recalage cyclique.

## Sources figées
- Track Atlas : dépôt `tobi/track-atlas`, commit `2d396b7b67c3195f4bf2c663615e3b134e0d651a`, fichier `tracks/imola/raw/layers/gp.geojson`, layout `gp`. Centreline OSM, licence ODbL 1.0.
- V361 : dépôt `often-called-pk/all-f1-tracks-gps`, commit `fec8e4b0ea38e180342e675081fdc8e0d8f29ee6`, fichier `circuits/it-1953.geojson`, layout `it-1953`.
- Les deux snapshots source sont inclus dans `V432/` pour rendre les tests reproductibles. Attribution OSM et obligations ODbL à conserver pour les données dérivées.

## Méthode
- Conversion des coordonnées WGS84 en coordonnées métriques locales équirectangulaires autour de 44,34°N / 11,71°E.
- Pour chaque sommet (hors doublon de fermeture) d'une ligne, calcul de la distance minimale au segment le plus proche de l'autre ligne.
- Mesure dans les deux sens : Atlas → V361 et V361 → Atlas.
- Aucun recalage géométrique n'est ajusté : les coordonnées géographiques sont comparées telles quelles.

## Résultats
| Mesure | Atlas → V361 | V361 → Atlas |
|---|---:|---:|
| Sommets contrôlés | 324 | 83 |
| Écart moyen | 1,893 m | 1,913 m |
| RMS | 2,289 m | 2,271 m |
| 95e percentile | 4,077 m | 3,675 m |
| Maximum | 5,287 m | 5,014 m |
| Sous 5 m | 321/324 | 82/83 |
| Sous 10 m | 324/324 | 83/83 |

Longueurs calculées sur les lignes WGS84 projetées localement :
- Track Atlas : 4 904,629 m.
- V361 GeoJSON : 4 898,212 m.
- Écart : 6,417 m.

**Conclusion V432 :** correspondance de forme complète très forte entre les deux lignes, sur tout le tour. Le résidu maximal reste inférieur à 5,3 m, sans recalage. La différence de longueur de 6,4 m est conservée comme mesure distincte et ne doit pas être masquée par un ajustement.

## Marqueurs de virages Track Atlas — précaution importante
Le fichier `tracks/imola/raw/track.json` fournit 19 points de virage, avec marqueurs de fraction de tour, direction et position. Le README de la source précise : 8 virages sur 19 nommés, 7/19 reconnus par correspondance de nom OSM et 12/19 positionnés par fraction du tour sur la ligne centrale. Ces marqueurs sont donc conservés comme **candidats Track Atlas**. Ils ne sont pas assimilés automatiquement aux stations officielles FIA T1–T19. La numérotation et les libellés doivent être rapprochés de la carte FIA avant validation.

La carte FIA 2025 confirme un tracé F1 de 4,909 km et 19 virages, mais les distances sectorielles/DRS seules ne donnent pas les abscisses absolues de chaque virage. Il faut encore faire la correspondance cartographique.

## Ce qui n'est pas validé
- Pas de stations FIA T1–T19 certifiées à ce stade.
- Pas de profil de largeur gauche/droite, pas de limites de piste locales.
- Pas de mesure de l'espace disponible à l'intérieur/extérieur.
- Pas de certification des duels à deux voitures ou des réintégrations.
- Aucune modification du moteur de course ni des règles.

## Artefacts
- `V432/imola_atlas_centerline_v432.geojson`
- `V432/imola_v361_reference_centerline_v432.geojson`
- `V432/imola_full_loop_alignment_v432.json`
- `V432/test_imola_full_loop_alignment_v432.py`
- Workflow `.github/workflows/v396-full-calendar-track-geometry.yml` étendu à V432.

## État
Géométrie de centreline : **alignement complet validé comme candidat de forme**. Latéralité / duels : **toujours bloqués**. Avancement global du projet : **87 %**, inchangé car ce jalon est encore une validation de source/centreline, pas une implémentation moteur.
