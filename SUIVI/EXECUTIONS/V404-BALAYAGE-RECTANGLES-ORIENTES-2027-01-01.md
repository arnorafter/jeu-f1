# V404 — balayage continu conservatif par rectangles orientés

Date : 1 janvier 2027

## Objectif
Réduire les intervalles non résolus de V402 sans remplacer les véhicules par des cercles circonscrits. V404 calcule, au milieu de sous-intervalles déterministes, la marge SAT des deux rectangles orientés puis soustrait une borne de mouvement couvrant la translation des centres et la rotation des coins sur le sous-intervalle.

## Garantie et limites
- Un sous-intervalle est certifié libre uniquement si la marge SAT au milieu est strictement supérieure à la borne translation + rotation.
- Un résultat non certifié reste « unresolved » : il n'est pas assimilé à une collision.
- Modèle explicite : centres interpolés linéairement et cap interpolé par le plus court arc angulaire entre les poses V393.
- Ce n'est pas une preuve pour une dynamique arbitraire, des accélérations non représentées, ni une trajectoire réelle non échantillonnée. Le nombre de subdivisions est configurable et borné.
- Aucun droit de passage, responsabilité, pénalité ou règle sportive n'est modifié.

## Tests et intégration
Tests unitaires : rectangles parallèles séparés, croisement entre deux poses, orientations relatives différentes et validation du nombre de subdivisions. V403 intègre maintenant V404 au scénario Hockenheim `inside_pass_clearance`, en complément de V402. Le workflow V403 exécute les tests V404 et compile le module.

## Résultats Hockenheim — CI du 1 janvier 2027
- Avec 64 subdivisions, 3 intervalles étaient certifiés et 1 restait non résolu. Le raffinement à 256 subdivisions certifie les **4 intervalles sur 4** du scénario intérieur avec marge, sur les cinq poses synthétiques existantes.
- Marges V404 à 256 subdivisions (gap SAT milieu / borne de mouvement) : 0–2 s = 0,5327 / 0,0480 m ; 2–4 s = 0,8912 / 0,0476 m ; 4–6 s = 0,0593 / 0,0511 m ; 6–8 s = 1,4147 / 0,0470 m. Les quatre bornes sont strictement inférieures au gap SAT.
- Extension multi-secteurs : **24 exécutions** (6 profils de duel × 4 points de départ à 350, 1 350, 2 450 et 3 550 m), chacune contrôlée sur 4 intervalles. Ces trajectoires sont des profils synthétiques V377 déplacés sur le centreline Hockenheim ; elles ne sont pas des données de course enregistrées.
- CI V403 run 53112350796 : 5 tests d'intégration et matrice 24 duels réussis ; 25 tests de régression V404/V402/V401/V393/V394/V395 réussis ; compilation réussie.

## Statut
V404 est un outil de preuve géométrique conservatif de recherche. Il ne rend pas Hockenheim production-ready et ne résout pas à lui seul la latéralité globale. Les 24 cas élargissent la couverture spatiale mais n'établissent pas encore la validation du moteur actif ni des trajectoires réelles en course. Pas de merge ni de déploiement.
