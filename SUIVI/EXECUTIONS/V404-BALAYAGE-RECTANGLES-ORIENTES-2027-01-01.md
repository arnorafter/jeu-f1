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

## Statut
V404 est un outil de preuve géométrique conservatif de recherche. Il ne rend pas Hockenheim production-ready et ne résout pas à lui seul la latéralité globale. Pas de merge ni de déploiement.
