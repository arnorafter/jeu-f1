# V410 — Résultat du raffinement Nürburgring — 2027-01-01

## Changement
Le test V405 des deux sondes Nürburgring a été porté à 4 096 subdivisions par intervalle pour réduire les intervalles non résolus sans modifier les dimensions des voitures, les trajectoires synthétiques, les seuils de contact ou les limites de piste.

## CI
Run V403 push : https://github.com/arnorafter/jeu-f1/actions/runs/53114005036

- V403 Hockenheim : 5 tests réussis.
- V405 Nürburgring : 3 tests réussis.
- Régression V404/V402/V401/V393/V394/V395 : 25 tests réussis.
- Compilation : réussie.

## Résultat des sondes Nürburgring
Centreline TUMFTM épinglé, 1 029 points, longueur 5 144,105 m, largeurs présentes mais statut qualité toujours `not_audited`.

| Virage sondé | Station | Chevauchements échantillonnés | Poses dans les limites | Intervalles certifiés libres | Non résolus |
|---|---:|---:|---|---:|---:|
| Courbure positive | 899,44 m | 0 | Oui | 3/4 | 1/4 |
| Courbure négative | 404,94 m | 0 | Oui | 4/4 | 0/4 |

Les trajectoires restent synthétiques. Le résultat ne valide pas les trajectoires réelles en course. Le premier virage conserve un intervalle non résolu même à 4 096 subdivisions : il n'est pas déclaré libre par défaut.

## État des cinq GP
- Hockenheim : centreline/largeurs concordantes et tests de duels synthétiques réussis ; reste la validation runtime et l'acceptation production.
- Nürburgring : une sonde sur deux entièrement certifiée sous le modèle V404 ; l'autre conserve un intervalle unresolved. Le delta GPS/TUMFTM de 1,141 % doit aussi être réconcilié.
- Abu Dhabi : le TUMFTM 5 546,570 m ne correspond pas à la référence GPS 5 231,371 m (écart -5,683 %). Ne pas mettre à l'échelle ni réutiliser les largeurs avant d'identifier le layout exact.
- Zandvoort : le TUMFTM 4 316,484 m diffère de la référence GPS 4 211,104 m (-2,441 %). Même blocage de layout.
- Imola : centreline GPS indépendante cohérente, mais aucune largeur gauche/droite suffisamment fiable n'est actuellement enregistrée ; le circuit reste non chargeable pour les duels.

## Suite
La priorité suivante est la réconciliation des layouts Abu Dhabi/Zandvoort, puis une source de largeurs traçable pour Imola. Ne pas contourner ces blocages par une mise à l'échelle uniforme, un transfert de largeur non vérifié ou une limite inventée.

Aucun changement des règles d'incidents, pénalités ou Safety Car. Aucun merge ni déploiement.
