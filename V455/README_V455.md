# V455 — Visuel du circuit en direct

V455 alimente le grand visuel de course de V261.

- Le tracé affiché vient du catalogue de lignes centrales V396 pour le Grand Prix sélectionné.
- Les 18 points de voiture sont projetés à partir de `progress_laps` produit par le moteur V101.
- Chaque point porte la couleur de son écurie et son numéro de position.
- Le navigateur interpole les points entre deux actualisations pour une animation continue.
- Safety Car, drapeau rouge, duel publié, dépassement confirmé et arrêt au stand sont signalés dans la zone d'événement ; les voitures concernées sont mises en évidence quand leur identifiant est disponible.

**Limite importante :** cette projection sert uniquement au suivi visuel du classement sur le circuit. Elle n'est pas une télémétrie instantanée à l'intérieur d'un tour et n'est jamais transmise à V377/V393 pour calculer un duel, une collision ou une responsabilité. La géométrie des duels reste soumise à son flux synchronisé distinct.

Les tests vérifient le chargement des 18 tracés du calendrier et la projection des 18 voitures.
