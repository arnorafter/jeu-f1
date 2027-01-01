# V388 — garde-fous sur l'orientation géométrique

V388 durcit l'audit V387 sans modifier ses dimensions, ses seuils SAT ou ses résultats historiques.

- Si les positions synchronisées ne permettent pas d'estimer une direction (déplacement nul ou dégénéré), l'audit échoue explicitement au lieu de supposer arbitrairement une orientation droite.
- Les horodatages non finis sont rejetés avant le calcul géométrique.
- Aucun cap de véhicule, rayon de courbure, largeur de piste ou dimension n'est inféré.

Les tests V387 restent exécutés, avec deux cas négatifs supplémentaires : intervalle de position dégénéré et horodatage NaN.
