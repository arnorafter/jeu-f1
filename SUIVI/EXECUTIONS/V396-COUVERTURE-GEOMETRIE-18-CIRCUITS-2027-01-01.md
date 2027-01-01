# V396 — Réconciliation géométrique des 18 circuits — 1 janvier 2027

## Objectif

Étendre V393–V395 à l'intégralité du calendrier officiel de 18 Grands Prix, sans confondre présence d'un centreline, présence des largeurs, correspondance de layout et validation par télémétrie.

## Sources et rapprochement

- V141 : 12 centreline TUMFTM.
- V361 : six ajouts pour fermer le calendrier, dont Imola depuis un GeoJSON indépendant (84 points, sans largeurs).
- V394 : 17 centreline TUMFTM avec largeurs gauche/droite par point, source épinglée au commit `e59595d1f3573b30d1ded6a08984935b957688e0`.
- V375 : direction de course et ordre des points contrôlés pour les 18 circuits.
- V115 : longueurs de référence gelées du jeu.
- V136 : seule validation d'alignement GPS/télémétrie actuellement acceptée pour Austin/COTA et Monza ; Abu Dhabi rejeté.

Les 17 centreline du paquet V394 correspondent exactement, point par point, aux centreline V141/V361 associés (erreur XY maximale 0 m). Le profil de largeur est donc associé au bon point, sans interpolation ni décalage d'index. Les 18 directions de course sont documentées comme vérifiées et l'ordre des points est déclaré conforme au sens de course dans V375.

## Résultat des 18 circuits

| Grand Prix | Points | Largeurs | Écart longueur vs V115 | Statut V396 |
|---|---:|---|---:|---|
| Abu Dhabi | 1 110 | Oui | +4,796 % | Rejeté — layout à réconcilier |
| Mexico | 860 | Oui | 0,000 % | Candidat — télémétrie non auditée |
| Canada | 872 | Oui | 0,000 % | Candidat — télémétrie non auditée |
| Brazil | 862 | Oui | 0,000 % | Candidat — télémétrie non auditée |
| Australia | 1 060 | Oui | 0,000 % | Candidat — télémétrie non auditée |
| Silverstone | 1 178 | Oui | 0,000 % | Candidat — télémétrie non auditée |
| Monza | 1 159 | Oui | 0,000 % | Pilote accepté V136 |
| Imola | 83 uniques | Non | +0,182 % | Candidat — largeur absente |
| Espagne | 931 | Oui | 0,000 % | Candidat — télémétrie non auditée |
| Autriche | 864 | Oui | 0,000 % | Candidat — télémétrie non auditée |
| Hockenheim | 914 | Oui | 0,000 % | Candidat — télémétrie non auditée |
| Nürburgring | 1 029 | Oui | 0,000 % | Candidat — télémétrie non auditée |
| Zandvoort | 864 | Oui | +1,434 % | Rejeté — layout à réconcilier |
| Japon | 1 161 | Oui | 0,000 % | Candidat — télémétrie non auditée |
| Belgique | 1 401 | Oui | 0,000 % | Candidat — télémétrie non auditée |
| Bahreïn | 1 082 | Oui | 0,000 % | Candidat — télémétrie non auditée |
| États-Unis / COTA | 1 102 | Oui | 0,000 % | Pilote accepté V136 |
| Chine | 1 090 | Oui | 0,000 % | Candidat — télémétrie non auditée |

*Les écarts sont calculés sur la longueur de la polyligne source fermée par rapport à la longueur V115. Les zéros sont arrondis au millième de pour cent.*

## Garde-fous implémentés

- `V396/full_calendar_track_geometry_v396.py` assemble les sources et expose un audit ordonné des 18 Grands Prix.
- Vérification stricte de la fermeture 18/18, de la provenance, des coordonnées et de la correspondance point-à-point entre les centreline et les largeurs.
- Vérification de l'existence d'une direction de course documentée et du sens des points pour chaque circuit.
- Les longueurs qui diffèrent de plus de 1 % de V115 sont bloquées : Abu Dhabi et Zandvoort.
- Austin et Monza seuls sont chargeables par défaut comme géométries pilote, conformément à V136.
- Les 13 autres circuits à largeur présente peuvent être chargés uniquement en recherche avec `allow_research_candidate=True`.
- Imola est bien réintégré comme géométrie alternative, mais reste recherche uniquement et sans largeur. Aucune largeur n'est inventée.
- Le chargeur V394 historique n'est pas modifié ; V396 apporte une vue complète et additive sans casser ses garde-fous existants.

## Limites restantes — ne pas annoncer la latéralité comme résolue pour 18/18

1. Il faut exécuter l'alignement GPS/télémétrie V136 pour les 13 candidats (Mexico, Canada, Brazil, Australia, Silverstone, Espagne, Autriche, Hockenheim, Nürburgring, Japon, Belgique, Bahreïn, Chine).
2. Zandvoort nécessite une source correspondant au layout F1 du jeu, et Abu Dhabi une géométrie correspondant à la longueur/layout V115.
3. Imola nécessite un centreline plus dense et un profil de largeur gauche/droite vérifié, plus l'alignement télémétrique.
4. Le pipeline V395 n'est pas encore raccordé au moteur de course actif sur ces géométries.
5. Les duels restent validés uniquement aux instants échantillonnés ; aucune certification continue entre échantillons n'est revendiquée.

## CI

Workflow : `.github/workflows/v396-full-calendar-track-geometry.yml`.
Il teste V396, les régressions V393/V394/V395, la fermeture V362, l'orientation V375 et la compilation des modules concernés. Run 53102256657 : completed / success. Le premier run 53102239088 a échoué avant le correctif des chemins d'import ; le run suivant confirme le workflow corrigé.

Aucun paramètre sportif, chrono, règlement, affinité ou résultat historique n'est modifié. Aucun merge, déploiement, paiement ou activation de facturation.
