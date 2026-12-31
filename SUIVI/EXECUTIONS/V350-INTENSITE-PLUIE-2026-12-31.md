# Exécution F1 — 31 décembre 2026 — audit GPS clôturé et V350 lancé

## Travail effectué
- Vérification directe des 12 désaccords V198 à partir de l'artefact V198 et des données sources V190/V192.
- Contrôle V199 des 35 snapshots par les échantillons GPS communs encadrant chaque timestamp de classement.
- Résultat V199 : 23 brackets concordants, 11 désaccords GPS persistants avant/après, 1 bracket traversant un changement d'ordre (Espagne 55/44), zéro dépassement confirmé.
- Rapport détaillé V198 mis à jour. Aucun classement, règle sportive, coefficient ou code de production modifié.
- Validation météo V349 confirmée : workflow 52958729876 vert, 45 tests réussis au total dans la chaîne V343–V349 et V342.
- Nouveau travail météo V350 : sensibilité à l'intensité de pluie, facteurs 0,80× / 1,00× / 1,10×, 18 GP × quatre profils, distances de course V272. Le calendrier de pluie, les températures V292, le vent, l'eau initiale et le drainage sont maintenus constants pour isoler l'intensité.
- V350 est une expérimentation de recherche ; aucun coefficient n'est promu et aucun moteur de production n'est modifié.

## Validation en attente
Workflow météo V350 [52959724525](https://github.com/arnorafter/jeu-f1/actions/runs/52959724525) déclenché sur le commit 2eca55f6bb7e0a59f5cae26ba2c10f65058587f0. Terminé avec succès : V343/V344/V346/V347/V348/V349/V350/V342 totalisent 50 tests réussis. L'artefact 18328410065 est disponible. Les résultats agrégés sont archivés dans SUIVI/EXECUTIONS/V350-RESULTATS-2026-12-31.md.

## Périmètre non travaillé
- Aucun développement incidents / Safety Car supplémentaire.
- Aucun changement des paramètres sportifs gelés, ratings, chronos, résultats historiques ou moteur course.
- Aucune fusion de PR ; PR #194 reste ouverte.
- Aucune dépense ou activation de facturation.
