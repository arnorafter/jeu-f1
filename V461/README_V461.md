# V461 — première séquence animée de dépassement

## Livré

La page de Grand Prix en direct affiche une séquence animée lorsqu'un événement `OVERTAKE_CONFIRMED` est émis par la session V261.

- Cadrage et ordre d'animation constants : approche, attaque, passage, résultat.
- Couleurs d'écurie appliquées aux deux voitures à partir de leur équipe présente dans le classement.
- Noms des pilotes et tour affichés.
- L'animation ne se déclenche qu'à partir d'un événement de dépassement confirmé ; elle ne fabrique pas un résultat de course.

## Limites actuelles

- Il s'agit d'une première animation 2D stylisée dans l'interface, pas encore d'une vidéo 3D photoréaliste ni d'une animation continue sur le circuit.
- Le moteur live ne publie pas encore les tentatives repoussées / défenses réussies comme événements distincts. Elles ne sont donc pas inventées par l'interface.
- Les accrochages restent pilotés par les événements d'incident réellement émis par le moteur ; ils n'ont pas encore leur propre séquence cinématique.
- Les livrées sont représentées pour l'instant par la couleur principale de l'écurie, pas par les textures officielles complètes.

## Suite technique

1. Émettre des événements de duel (attaque engagée, défense réussie, dépassement réussi, contact) depuis le moteur de course.
2. Relier les événements à la même séquence de caméra et à des animations spécifiques de résultat.
3. Remplacer les silhouettes stylisées par des modèles de voitures et livrées détaillés, tout en conservant la chronologie déterministe.
