# V432 — Abu Dhabi : centreline OSM actuelle et validation des duels latéraux

Date : 1 janvier 2027  
Branche : `feature/v396-full-calendar-track-geometry`  
PR : [#243](https://github.com/arnorafter/jeu-f1/pull/243) — reste en brouillon

## Objectif

Remplacer la dépendance exclusive à la candidate V406 par une extraction documentée du tracé Grand Prix Yas Marina 2021+, puis vérifier si une géométrie plus dense permet de stabiliser le classement intérieur/extérieur dans deux zones séparées. Aucun bord de piste ne doit être extrapolé depuis une centreline.

## Source et identité du tracé

- Référentiel FIA 2025 : 5 281 m, 16 virages, tracé actuel.
- Publication officielle Yas Marina de novembre 2021 : nouveau tracé Grand Prix de 5,28 km et 16 virages.
- Race Track Atlas, commit `2d396b7b67c3195f4bf2c663615e3b134e0d651a`, fichier `tracks/yas-marina/raw/layers/gp.geojson`.
- Relation OpenStreetMap : [11378665](https://www.openstreetmap.org/relation/11378665), snapshot OSM du 12 juin 2026, 7 ways membres.
- Géométrie GP : 351 coordonnées, boucle fermée, sens antihoraire. La documentation Atlas identifie explicitement la configuration Grand Prix 5 281 m / 16 virages et cette relation OSM comme centreline.
- Attribution et licence : © OpenStreetMap contributors, ODbL 1.0. L'attribution et les obligations ODbL sont conservées dans le JSON V432.
- Les 16 marqueurs de virage Atlas sont décrits par leur auteur comme placés par fraction de tour ; 0/16 ne sont pas appariés par nom OSM. Ils ne sont donc pas utilisés comme stations FIA exactes.

Références :
- [FIA — carte Yas Marina 2025](https://www.fia.com/system/files/decision-document/2025_yas_marina_event_-_circuit_map_-_yas_marina_2025.pdf#page=2)
- [FIA — carte du Grand Prix 2021](https://www.fia.com/sites/default/files/decision-document/2021%20Yas%20Marina%20Event%20-%20Event%20Notes%20V2.pdf#page=7)
- [Yas Marina — présentation du nouveau tracé 2021](https://www.yasmarinacircuit.com/en/w/track-reveal-1)
- [Race Track Atlas — Yas Marina](https://github.com/tobi/track-atlas/tree/2d396b7b67c3195f4bf2c663615e3b134e0d651a/tracks/yas-marina)

## Contrôle géométrique

Toutes les longueurs ci-dessous sont recalculées sur les polylignes projetées localement, sans mise à l'échelle préalable.

| Source | Points | Longueur calculée | Écart vs FIA |
|---|---:|---:|---:|
| FIA, référence publiée | — | 5 281,0 m | — |
| V406, candidate existante | 133 | 5 292,744 m | +11,744 m (+0,222 %) |
| OSM / Track Atlas V432 | 351 | 5 296,915 m | +15,915 m (+0,301 %) |

- Différence de longueur OSM–V406 : 4,171 m.
- Recalage circulaire de similarité sur 400 échantillons à arc égal, dans les deux sens : RMS 3,044 m ; facteur d'échelle 1,000317 ; rotation -0,0204° ; meilleur sens identique, décalage cyclique 390 échantillons.
- Conclusion : la source OSM actuelle corrobore fortement la forme de la candidate V406. Les deux extractions sont OSM-derived ; ce résultat est une corroboration de centreline et non deux levés topographiques indépendants.
- La source TUM de V430 reste rejetée : elle correspond à l'ancienne configuration 5,554 km / 21 virages.

## Résultat latéral V432

La centreline OSM est convertie en `TrackGeometryV393`, rééchantillonnée à 10 m le long de la même ligne. Aucun point de largeur n'est ajouté.

Deux fenêtres de virage séparées d'environ 2 420 m ont été retenues par stabilité du signe de courbure sur les stations de contrôle +6, +10, +20, +30 et +36 m :

| Fenêtre | Station depuis la ligne de départ | Courbure signée |
|---|---:|---:|
| W1 | 2 730 m | -0,06773166 |
| W2 | 5 150 m | -0,04892617 |

Pour chacune des deux fenêtres, deux probes synthétiques ont été exécutés : attaque côté intérieur et attaque côté extérieur. Chaque probe utilise un pas temporel de 1 s sur 8 s (9 frames), 18 voitures simulées, et deux participants au duel.

Résultat des quatre probes :
- 0 chevauchement de rectangles échantillonné ;
- 0 intervalle balayé non résolu par V413 ;
- gate continu V413 accepté ;
- garde-fou V429 accepté ;
- identité de la voiture intérieure constante sur toutes les frames de chevauchement longitudinal ;
- aucune marge de bord calculée : les marges restent `UNKNOWN`.

Dimensions de véhicules utilisées par ce test synthétique : 4,5 m × 2,0 m. Ce test n'est pas une télémétrie réelle et ne constitue pas une certification de course en production.

## Largeurs et limites de piste — toujours bloquées

- La relation OSM et le GeoJSON Track Atlas fournissent une centreline, pas deux bords de piste.
- Contrôle des 38 éléments OSM de l'extraction : zéro champ `width` ou `width:*`.
- Aucun profil station par station gauche/droite, aucune ligne de bord et aucun polygone de chaussée n'a été livré par cette source.
- La largeur générale de 12 m publiée dans certaines brochures n'est pas convertie en largeur locale ; aucune largeur générique n'est injectée.
- Par conséquent : marges de bord inconnues, statut dans/hors piste inconnu, aucune pénalité de sortie de piste ne peut être décidée à partir de V432.

## CI et intégration

- [GitHub Actions V396 — run 53138886725](https://github.com/arnorafter/jeu-f1/actions/runs/53138886725) : **success**.
- 52 tests de la suite principale, 15 tests de régression, puis `compileall` incluant V432 : tous réussis.
- Fichiers : `V432/abu_dhabi_osm_centerline_v432.json` et `V432/test_abu_dhabi_osm_centerline_v432.py`.
- Workflow : `.github/workflows/v396-full-calendar-track-geometry.yml` inclut V432 dans les déclencheurs, les tests et compileall.
- HEAD du code V432 testé par la CI : `6e22e14193eb70cf23dd8e23ef55c1111599f5b9`. Les commits suivants ne modifient que le rapport et les fichiers de suivi : `28b2976a7343fb4943ebe858881af4777979e9c5`, `6dc868d4fc66cf6adac671ad97f34a016a7d3c68`, `4254edfcd2513a0fa2d656b67438f2370a1a456d`.
- PR #243 reste draft, non fusionnée. Aucun déploiement.

## Décision

**Validé :** identité du tracé actuel, centreline OSM fermée, cohérence de forme avec V406, deux fenêtres distinctes de duel synthétique, stabilité intérieur/extérieur à 1 s sous V429 et gate V413 sans intervalle non résolu.

**Non validé :** bords locaux gauche/droite, marges de bord, limites de piste, responsabilité d'une sortie de piste, certification complète de tous les secteurs.

Abu Dhabi est donc débloqué pour la classification géométrique intérieur/extérieur sur deux fenêtres de test. Le circuit n'est pas encore certifié intégralement pour la gestion des limites de piste : le seul blocage géométrique restant identifié est l'obtention d'un profil fiable des bords locaux du tracé actuel.

Avancement global du projet maintenu à 87 % ; delta fonctionnel global +0. Aucun changement de moteur, de règles sportives ou de pondération.
