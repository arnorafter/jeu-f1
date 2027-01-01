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

Les 17 centreline du paquet V394 correspondent exactement, point par point, aux centreline V141/V361 associés (erreur XY maximale 0 m). Le profil de largeur est donc associé au bon point, sans interpolation ni décalage d'index. Les 18 directions de course sont documentées comme vérifiées et l'ordre des points est déclaré conforme au sens de course dans V375. Le rapprochement V178 apporte en plus 7 contrôles synchronisés GPS/car_data réussis (42 tours, RMSE inférieur à 10 m), sur Bahreïn, Silverstone, Spa, Canada, Japon, Monza et Autriche. COTA reste accepté par V136 avec sa source distincte.

## Résultat des 18 circuits

| Grand Prix | Points | Largeurs | Écart longueur vs V115 | État télémétrie / géométrie |
|---|---:|---|---:|---|
| Abu Dhabi | 1 110 | Oui | +4,796 % | Rejeté : layout + alignement V178 (RMSE 81,959 m) |
| Mexico | 860 | Oui | 0,000 % | Pas de car_data qualifying dans la source V178 |
| Canada | 872 | Oui | 0,000 % | Contrôle GPS/car_data V178 réussi (RMSE 4,586 m) |
| Brazil | 862 | Oui | 0,000 % | Exclu : session sprint, pas qualifying |
| Australia | 1 060 | Oui | 0,000 % | Pas de car_data qualifying dans la source V178 |
| Silverstone | 1 178 | Oui | 0,000 % | Contrôle GPS/car_data V178 réussi (RMSE 5,434 m) |
| Monza | 1 159 | Oui | 0,000 % | Pilote accepté V136 ; contrôle V178 réussi (3,834 m) |
| Imola | 83 uniques | Non | +0,182 % | Centreline retrouvé ; largeur absente ; alignement V178 rejeté (88,670 m) |
| Espagne | 931 | Oui | 0,000 % | Alignement V178 rejeté (10,972 m) |
| Autriche | 864 | Oui | 0,000 % | Contrôle GPS/car_data V178 réussi (4,271 m) |
| Hockenheim | 914 | Oui | 0,000 % | Pas de télémétrie continue qualifying |
| Nürburgring | 1 029 | Oui | 0,000 % | Pas de télémétrie continue qualifying |
| Zandvoort | 864 | Oui | +1,434 % | Rejeté — layout à réconcilier |
| Japon | 1 161 | Oui | 0,000 % | Contrôle GPS/car_data V178 réussi (3,313 m) |
| Belgique | 1 401 | Oui | 0,000 % | Contrôle GPS/car_data V178 réussi (4,927 m) |
| Bahreïn | 1 082 | Oui | 0,000 % | Contrôle GPS/car_data V178 réussi (6,422 m) |
| États-Unis / COTA | 1 102 | Oui | 0,000 % | Pilote accepté V136 |
| Chine | 1 090 | Oui | 0,000 % | Pas de car_data qualifying dans la source V178 |

*Les écarts sont calculés sur la longueur de la polyligne source fermée par rapport à la longueur V115. Les zéros sont arrondis au millième de pour cent.*

## Garde-fous implémentés

- `V396/full_calendar_track_geometry_v396.py` assemble les sources et expose un audit ordonné des 18 Grands Prix.
- Vérification stricte de la fermeture 18/18, de la provenance, des coordonnées et de la correspondance point-à-point entre les centreline et les largeurs.
- Vérification de l'existence d'une direction de course documentée et du sens des points pour chaque circuit.
- Les longueurs qui diffèrent de plus de 1 % de V115 sont bloquées : Abu Dhabi et Zandvoort.
- Austin et Monza seuls gardent le statut pilote accepté V136.
- Six autres circuits ont passé le contrôle synchronisé GPS/car_data V178 (Canada, Silverstone, Autriche, Japon, Belgique, Bahreïn) ; ils restent en recherche uniquement tant que l'alignement GPS/portions V136 et les duels V393 ne sont pas validés.
- Six circuits restent sans contrôle GPS/car_data qualifying accepté dans V178 : Mexico, Brazil, Australia, Hockenheim, Nürburgring et Chine. Brazil est exclu pour mismatch sprint/qualifying ; Hockenheim et Nürburgring n'ont pas de flux continu.
- L'Espagne échoue de peu au seuil d'alignement V178 (10,972 m). Imola échoue nettement (88,670 m) et n'a pas de largeurs. Abu Dhabi échoue aussi (81,959 m) en plus de son écart de layout.
- Mexico, Brazil, Australia, Chine et Zandvoort ont des expositions diagnostiques dans l'archive secondaire V308, mais les conditions météo n'y sont pas vérifiées ; elles ne sont pas promues en données de validation.
- Imola est bien réintégré comme géométrie alternative, mais reste recherche uniquement et sans largeur. Aucune largeur n'est inventée.
- Le chargeur V394 historique n'est pas modifié ; V396 apporte une vue complète et additive sans casser ses garde-fous existants.

## Limites restantes — ne pas annoncer la latéralité comme résolue pour 18/18

1. Il faut poursuivre l'alignement GPS/portions V136 et les duels V393 pour les six circuits qui ont passé V178 mais ne sont pas encore validés comme COTA/Monza : Canada, Silverstone, Autriche, Japon, Belgique et Bahreïn.
2. Mexico, Brazil, Australia, Chine, Hockenheim et Nürburgring nécessitent une source qualifying synchronisée et vérifiable ; le Brazil actuellement présent est une session sprint.
3. L'Espagne doit faire l'objet d'une correction d'alignement (10,972 m vs seuil 10 m). Imola nécessite un centreline plus dense, des largeurs vérifiées et une nouvelle géométrie alignable.
4. Zandvoort nécessite une source correspondant au layout F1 du jeu, et Abu Dhabi une géométrie correspondant à la longueur/layout V115.
5. Le pipeline V395 n'est pas encore raccordé au moteur de course actif sur ces géométries.
6. Les duels restent validés uniquement aux instants échantillonnés ; aucune certification continue entre échantillons n'est revendiquée.

## CI

Workflow : `.github/workflows/v396-full-calendar-track-geometry.yml`.
Il teste V396, les régressions V393/V394/V395, la fermeture V362, l'orientation V375, les données V178 et la compilation des modules concernés. Run 53102446486 : completed / success sur le code V396 intégrant V178. Le run 53102425992 a testé le jeu de tests précédent (qui attendait encore 13 candidats) ; la version corrigée est verte.

Aucun paramètre sportif, chrono, règlement, affinité ou résultat historique n'est modifié. Aucun merge, déploiement, paiement ou activation de facturation.
