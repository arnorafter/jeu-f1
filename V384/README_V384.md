# V384 — bibliothèque de scénarios de dépassement

V384 ajoute quatre profils réutilisables, compatibles avec le coordinateur V381 :

| Scénario | Intention |
|---|---|
| `inside_pass` | Dépassement par l'intérieur |
| `outside_pass` | Dépassement par l'extérieur |
| `side_by_side` | Duel côte à côte prolongé |
| `aborted_attempt` | Tentative avortée et retour derrière |

Chaque profil fournit les cinq points de consigne latéraux de l'attaquant et du défenseur. Le calendrier complet est divisé en quatre phases contiguës : approche, côte à côte, sortie, retour.

## Utilisation

Le scénario est construit à partir d'un flux V377 existant. Les identifiants des deux participants sont fournis par l'appelant. Le plan retourné peut être transmis à V381, puis au suivi latéral V380 et à l'audit V383.

## Ce qui n'est pas figé

Les offsets latéraux des profils sont des valeurs de scénario de test, pas des dimensions ou des réglages de voiture homologués. Les distances longitudinales, le rayon d'enveloppe, les vitesses/accélérations latérales et les seuils de réussite restent des entrées explicites de la simulation.

La bibliothèque décrit des trajectoires à tester ; elle ne prétend pas qu'un dépassement réussit automatiquement. Le scénario avorté ne force notamment aucun résultat longitudinal.
