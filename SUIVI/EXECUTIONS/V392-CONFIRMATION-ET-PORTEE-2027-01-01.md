# V392 — confirmation de validation et portée réelle — 1 janvier 2027

## Intérêt pour le jeu
V392 est un filtre géométrique conservatif pour les duels à deux voitures. Il permet d'écarter certains intervalles où les enveloppes des deux voitures ne peuvent pas se rencontrer, sous l'hypothèse explicite d'une interpolation linéaire des centres. Les intervalles restants sont seulement « non résolus » : ils ne constituent pas une collision confirmée.

Ce filtre n'est pas une fonctionnalité visible du jeu et n'est pas, à lui seul, indispensable au gameplay. Son intérêt est technique : réduire les cas à examiner plus précisément et éviter de transformer une proximité en collision certaine. Il ne décide ni de la priorité intérieur/extérieur, ni de la responsabilité, ni d'une sortie de piste.

## Validation réelle
- PR #241, branche `feature/v392-conservative-swept-clearance`, HEAD moteur/test/documentation/CI : `61d7f4a4e7b1f2311b82ebac0624101e8e44ff7c`.
- GitHub Actions run 53097904644 : `completed / success`.
- Workflow : `V392 Conservative Swept Clearance`.
- Tests V392, régressions V391/V390/V389/V387/V385 et compilation V377–V392 déclarés dans le workflow.
- PR #241 reste ouverte en brouillon, non fusionnée.

## Limites et priorité
- Hypothèse de déplacement linéaire des centres entre les mesures.
- Pas de géométrie réelle du virage, de limites de piste fiables ni de validation de la trajectoire latérale physique.
- Pas de décision sportive produite par V392.
- La priorité demeure le duel crédible à deux voitures et la latéralité en virage. Les situations à trois voitures ou plus restent secondaires.
- Ne pas commencer le chapitre incidents/pénalités/Safety Car tant que le verrou de latéralité n'est pas levé.
- Aucun paramètre sportif, résultat antérieur ou règle validée modifié. Aucun merge, déploiement, paiement ou activation de facturation.
