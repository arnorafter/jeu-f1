# V455 — garde d'intégrité du flux grille complète

Date : 2 janvier 2027, 14:58 Europe/Paris

## Contrôles de départ
- Dépôt : arnorafter/jeu-f1.
- Branche de travail : feature/v393-track-frame-duel-geometry.
- HEAD initial contrôlé : fad5a3eda2c62e28f642bbe4218597b9ad2a588d.
- Branche de référence : main, HEAD observé : 123e3fcf6a6c266747da5ced9c3583d0ebda3df5.
- PR #242 : ouverte, non fusionnée ; tête de branche initiale confirmée.
- V455 et V261 sur la tête initiale : GitHub Actions terminés avec succès, y compris import de l'archive historique, tests du pont live et compilation.

## Modification ciblée
V455 vérifie désormais que le snapshot de grille contient 18 identifiants de voiture non vides et uniques, et refuse les valeurs progress_laps non finies. Cela évite de publier une visualisation qui dupliquerait un marqueur ou placerait une voiture à partir d'une valeur NaN/inf. Aucun calcul de progression, aucune règle sportive, aucun paramètre géométrique ne change.

## Tests ajoutés
- Refus de deux voitures portant le même identifiant dans une grille de 18 entrées.
- Refus d'une progression non finie.
- Les tests existants de projection des 18 voitures, couleurs d'écurie et refus de grille partielle sont conservés.

## Commits
- 07b189f — garde d'unicité et de progression finie.
- d49ef79 — tests de régression.
- 2ad62c6 — validation numérique simplifiée avec math.isfinite.

## CI
La validation post-modification est déclenchée par les commits ci-dessus ; son résultat doit être lu avant de déclarer cette livraison validée.

Aucun merge, déploiement, paiement ou activation de facturation.
