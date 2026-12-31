# V374 — détermination simplifiée intérieur / extérieur

## Règle
- Le décalage latéral signé est exprimé par rapport à la ligne centrale et dans le sens de circulation : positif = droite, négatif = gauche.
- Dans un virage à droite, la droite est l'intérieur ; dans un virage à gauche, la gauche est l'intérieur.
- Si l'attaquant est à l'intérieur et déjà significativement à hauteur avant le point de corde, le pilote extérieur doit laisser un espace utilisable.
- Laisser cet espace ne signifie pas céder la position. Les deux voitures peuvent continuer côte à côte.

## Limites de données
V92/V155 détectent déjà les duels et leur ordre longitudinal, mais le flux V157/V158 ne transporte actuellement qu'une erreur latérale non signée (distance à la trajectoire), pas le côté gauche/droite. V86 ne publie pas encore de snapshots intra-tour. V374 est donc un résolveur compact prêt à être raccordé, mais il ne prétend pas être actif en course tant qu'un décalage latéral signé n'est pas produit par le runtime.

Le booléen d'engagement avant le point de corde doit provenir d'une observation runtime fiable. Aucun seuil de longueur de voiture, aucune position, aucun angle et aucune donnée ne sont inventés ici.

## Validation
`PYTHONPATH=V374 python -m unittest discover -s V374 -p 'test_*.py' -v`

Les tests couvrent les virages à gauche et à droite, les deux côtés, l'engagement insuffisant et l'ambiguïté sur la ligne centrale.
