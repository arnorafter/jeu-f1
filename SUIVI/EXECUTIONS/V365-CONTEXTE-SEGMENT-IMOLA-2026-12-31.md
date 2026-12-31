# Exécution V365 — diagnostic contextuel du segment long d'Imola

Date : 31 décembre 2026 — 16h08 Europe/Paris

## Vérifications préalables
- Référence `main` après fusion V364 : `29b179056f5f6449127f2cef2d371e224b54766b`.
- V364 / PR #210 fusionnée après réussite des quatre workflows : V364 audit, V318 chronométrie gelée, V294 physique pluie et V295/V296 intégration saison.
- Branche V365 créée depuis `main` : `feature/v365-imola-long-segment-context-audit`.

## Résultat géométrique
- Imola V361 : 84 points.
- Segment maximal à l'index 54 : 427,28 m.
- Segment précédent : 12,63 m ; segment suivant : 5,98 m.
- Écart de cap entrée : 7,96° ; écart de cap sortie : 23,35°.
- Les caps d'extrémité sont compatibles avec une longue portion droite ou faiblement courbe, mais ne permettent pas d'exclure une courbure non échantillonnée au milieu du segment.
- Conclusion : un segment de cette longueur n'est pas un défaut en soi s'il représente une ligne droite. Ne pas le supprimer, le subdiviser ou l'interpoler sans référence géométrique indépendante.

## Contrôle des sources
- Le GeoJSON Imola de `often-called-pk/all-f1-tracks-gps` et celui de `bacinger/f1-circuits` ont le même SHA de blob GitHub : `90aebe557a9f37960c612ea341beb143ee30198d`. Il s'agit du même contenu, pas de deux sources indépendantes.
- Le README de `TUMFTM/racetrack-database` ne liste pas Imola.
- La carte FIA 2025 fournit la forme officielle et la longueur de 4,909 km, mais pas de coordonnées numériques détaillées pour contrôler l'intérieur du segment.

## Livrable V365
- Module d'audit contextuel des segments longs.
- Cinq tests unitaires.
- Workflow GitHub Actions dédié.
- Rapport et suivi append-only.
- Le diagnostic expose les caps et angles aux deux extrémités, sans seuil arbitraire et sans déclarer une rectitude certifiée.

## Invariants
Aucune coordonnée V361, largeur, donnée V115, chrono, coefficient, règle sportive, physique, pneus ou comportement Safety Car modifié. Aucune dépense, facturation ou moyen de paiement activé.

## Validation
La CI V365 est déclenchée par la PR ; résultat à vérifier avant toute fusion. Aucun test vert n'est revendiqué à ce stade.
