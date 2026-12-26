# V198 — comparaison point par point entre rang et GPS

## Objectif
V198 compare chaque snapshot de position V190 aux échantillons GPS V192 les plus proches pour les deux pilotes, après projection sur les centerlines V141 disponibles.

## Méthode
- Conserver les timestamps communs exacts des deux flux de position.
- Pour chaque snapshot, sélectionner indépendamment le plus proche échantillon GPS enregistré pour chaque pilote.
- Comparer l'ordre du classement officiel à l'ordre longitudinal estimé par projection GPS.
- Conserver les offsets temporels, distances au centerline et erreurs d'alignement.

## Garde-fous
- Aucun échantillon GPS ou rang n'est interpolé.
- Aucun seuil temporel ou spatial n'est introduit.
- Un désaccord n'est pas résolu automatiquement ; il reste visible avec ses données sources.
- Le classement ne donne pas la position latérale et la projection GPS ne confirme pas un dépassement.
- `pass_confirmed=false` pour tous les événements.

## Exécution
`python -m V198.audit_position_gps_pointwise_v198 --v190 V190/overtake_telemetry_context_v190.json --v192 V192/full_lap_overtake_telemetry_v192.json`

## Tests
`PYTHONPATH=. pytest -q V198/test_audit_position_gps_pointwise_v198.py`


## Résultat vérifié — 26 décembre 2026
- Workflow V198 réussi : [run 51933897986](https://github.com/arnorafter/jeu-f1/actions/runs/51933897986), artefact [17906527073](https://github.com/arnorafter/jeu-f1/actions/runs/51933897986/artifacts/17906527073).
- 3 tests unitaires réussis ; collecte des artefacts V190 et V192 réussie ; audit point par point terminé ; artefact JSON téléversé.
- 18 circuits et 48 candidats conservés : 31 candidats comparables avec les géométries V141, 12 sans centerline V141, 5 sans correspondance de tour V192. 35 comparaisons point par point : 23 accords et 12 désaccords entre rang enregistré et ordre longitudinal GPS. Aucun dépassement confirmé.
- Le résultat conserve maintenant, pour chaque comparaison, l'écart temporel signé entre les échantillons GPS retenus pour l'attaquant et le défenseur, ainsi que sa valeur absolue. Les deux flux GPS sont ici appariés au même timestamp dans les 35 comparaisons ; le décalage temporel individuel GPS/snapshot de position atteint au maximum 0,187 s.
- Australie 20/23 : au snapshot de position exact, rang = attaquant devant, GPS = défenseur devant ; GPS commun à -0,088 s, écart longitudinal -2,934 m. Au snapshot suivant (+0,388 s), rang et GPS indiquent tous deux le défenseur devant ; GPS commun à -0,016 s, écart -4,281 m.
- Abu Dhabi 63/10 : au snapshot exact, rang et GPS indiquent l'attaquant devant ; GPS commun à -0,012 s, écart +1,272 m. Au snapshot suivant (+0,047 s), le rang s'inverse mais le GPS disponible reste le même échantillon à -0,059 s : il ne permet donc pas de vérifier le changement postérieur.
- Interprétation limitée : ces écarts peuvent relever du décalage entre les flux ou de la projection géométrique ; aucune causalité ni position latérale n'est établie. Aucun arbitrage automatique.
- Régression V86 élargie : [run 51933898029](https://github.com/arnorafter/jeu-f1/actions/runs/51933898029), **337 tests réussis, 1 ignoré**, conclusion success. Le job comprend les tests V198 et l'audit complet V198.
- Toutes les règles sportives, coefficients, pondérations et les 18 manches restent inchangés.
