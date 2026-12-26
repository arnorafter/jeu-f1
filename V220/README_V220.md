# V220 — validation stricte des identifiants d'incidents

V220 ajoute une couche additive avant V219. Elle vérifie que les 18 identifiants de grille et les identifiants des voitures affectées sont des chaînes non vides avant toute opération d'ensemble ou délégation.

Les entrées valides sont ensuite transmises au validateur V219 existant. La course continue d'utiliser l'orchestration V218 inchangée. Aucun incident n'est généré et aucune règle sportive, pénalité, physique ou classification n'est modifiée.

Tests ciblés : types non textuels, chaîne vide, conteneur de grille invalide, séquence d'affectation invalide et normalisation d'une observation valide.
