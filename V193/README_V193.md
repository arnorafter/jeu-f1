# V193 — audit géométrique des tours complets

## Objectif
V193 confronte les flux GPS bruts de V192 aux géométries TUMFTM déjà présentes dans V141. Il déduplique les tours pilote/séance, aligne chaque trajectoire par rotation et translation rigides (ICP multi-départs), puis publie des métriques géométriques.

## Couverture géométrique
La base V141 contient 12 centerlines détaillés. V193 utilise uniquement les correspondances explicites du dictionnaire du code ; aucune géométrie n'est inventée pour les circuits absents. Un circuit sans géométrie reste présent avec le statut `NO_CENTERLINE_IN_V141`.

## Résultat vérifié — exécution V193
- CI réussie : [exécution 51930783063](https://github.com/arnorafter/jeu-f1/actions/runs/51930783063), tests unitaires et audit géométrique terminés avec succès.
- Artefact : [17905178729](https://github.com/arnorafter/jeu-f1/actions/runs/51930783063/artifacts/17905178729).
- Les 18 circuits sont conservés dans le rapport.
- 12 circuits ont une géométrie V141 ; 11 ont à la fois des tours GPS appariés et une géométrie exploitable. Le Japon possède une géométrie mais aucun des trois candidats V192 n'a trouvé de tour correspondant.
- 71 tours pilote distincts ont été dédupliqués depuis les 43 événements V192 ; 52 ont pu être alignés sur une géométrie. Les 19 autres restent sans alignement car leur circuit n'a pas de centerline V141 (Bahreïn, Grande-Bretagne, Belgique et Imola).
- Sur les 52 alignements : RMSE médiane 4,136 m, minimum 2,858 m, maximum 9,600 m ; distance médiane par point médiane 2,796 m ; percentile 95 médian 8,162 m.
- Cohérence de direction mesurée entre 99,329 % et 100 % ; progression signée estimée entre 0,964 et 1,042 tour. Ce sont des indicateurs de cohérence géométrique, pas une validation sportive.
- Le ratio longueur GPS / longueur centerline varie de 94,072 % à 108,184 % (médiane 98,835 %).

### Résumé par circuit
| Circuit | Tours pilote alignés | RMSE médiane (m) |
|---|---:|---:|
| Chine | 5 | 4,86 |
| Australie | 5 | 6,20 |
| Canada | 5 | 3,42 |
| Espagne | 4 | 6,58 |
| Autriche | 5 | 4,08 |
| Pays-Bas | 6 | 4,22 |
| Italie — Monza | 5 | 2,93 |
| États-Unis — Austin | 5 | 3,80 |
| Mexique | 6 | 4,13 |
| Brésil | 2 | 3,74 |
| Abu Dhabi | 4 | 8,84 |

## Métriques
Pour chaque tour pilote distinct :
- erreur quadratique d'alignement, distance médiane et percentile 95 ;
- couverture des sommets de centerline observés et plus grand intervalle non observé ;
- cohérence du sens de progression et estimation du nombre de tours parcourus ;
- longueur de trajectoire GPS comparée à la longueur du centerline ;
- nombre d'échantillons GPS et d'échantillons de position.

Les coordonnées OpenF1 sont multipliées par 0,1 pour être exprimées en mètres, conformément à la méthode d'alignement V182. Les coordonnées V141 sont décrites en mètres. Aucune interpolation n'est effectuée.

## Garde-fous
- Tous les résultats restent `DIAGNOSTIC_ONLY`. Aucun seuil d'acceptation n'est introduit et aucun dépassement n'est confirmé.
- Les échantillons de position OpenF1 restent une source distincte et clairsemée (1 à 16 par tour pilote dans V192) ; ils ne sont pas remplacés par la projection GPS.
- Les circuits sans centerline et les tours sans correspondance restent explicitement recensés.
- Aucune règle sportive, aucun coefficient, aucune fenêtre de dépassement et aucun attribut de pilote du jeu ne sont modifiés.
- La géométrie TUMFTM conserve sa licence et son attribution originales.

## Exécution
`python -m V193.audit_full_lap_centerline_v193 --v192 V192/full_lap_overtake_telemetry_v192.json`

## Tests
`PYTHONPATH=. pytest -q V193/test_audit_full_lap_centerline_v193.py`
