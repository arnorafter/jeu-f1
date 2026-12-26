# V193 — audit géométrique des tours complets

## Objectif
V193 confronte les flux GPS bruts de V192 aux géométries TUMFTM déjà présentes dans V141. Il déduplique les tours pilote/séance, aligne chaque trajectoire par rotation et translation rigides (ICP multi-départs), puis publie des métriques géométriques.

## Couverture géométrique
La base V141 contient 12 centerlines détaillés. V193 utilise uniquement les correspondances explicites du dictionnaire du code ; aucune géométrie n'est inventée pour les circuits absents. Un circuit sans géométrie reste présent avec le statut `NO_CENTERLINE_IN_V141`.

## Métriques
Pour chaque tour pilote distinct :
- erreur quadratique d'alignement, distance médiane et percentile 95 ;
- couverture des sommets de centerline observés et plus grand intervalle non observé ;
- cohérence du sens de progression et estimation du nombre de tours parcourus ;
- longueur de trajectoire GPS comparée à la longueur du centerline ;
- nombre d'échantillons GPS et d'échantillons de position.

Les coordonnées OpenF1 sont multipliées par 0,1 pour être exprimées en mètres, conformément à la méthode d'alignement V182. Les coordonnées V141 sont déjà décrites en mètres. Aucune interpolation n'est effectuée.

## Garde-fous
- Les résultats sont exclusivement `DIAGNOSTIC_ONLY`. Aucun seuil d'acceptation n'est introduit et aucun dépassement n'est confirmé.
- Les échantillons de position OpenF1 restent une source distincte et clairsemée ; ils ne sont pas remplacés par la projection GPS.
- Les circuits sans centerline et les tours sans correspondance restent explicitement recensés.
- Aucune règle sportive, aucun coefficient, aucune fenêtre de dépassement et aucun attribut de pilote du jeu ne sont modifiés.
- La géométrie TUMFTM conserve sa licence et son attribution originales.

## Exécution
`python -m V193.audit_full_lap_centerline_v193 --v192 V192/full_lap_overtake_telemetry_v192.json`

## Tests
`PYTHONPATH=. pytest -q V193/test_audit_full_lap_centerline_v193.py`
