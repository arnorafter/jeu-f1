# V219 — prévalidation des observations d'incidents

V219 ajoute un contrôle d'entrée avant de lancer V218 et sa simulation complète.

- Vérifie la liste exacte des 18 voitures, les IDs d'événement uniques, le code, l'horodatage fini/non négatif, la provenance, le texte descriptif et les voitures concernées.
- Trie les observations par horodatage puis ID, et les normalise dans l'ordre officiel de la grille.
- En cas d'entrée invalide, l'orchestration physique V216/V218 n'est pas appelée.
- Pour une entrée valide, V219 délègue intégralement à V218 ; aucune physique, pénalité, classification ou règle sportive n'est modifiée.
- V218/V217 restent conservées et continuent de refaire leur validation finale.

V219 ne génère aucun incident et ne définit aucune conséquence sportive.
