# V374 — détermination simplifiée intérieur / extérieur

## Règle
- Le décalage latéral signé est exprimé par rapport à la ligne centrale et dans le sens de circulation : positif = droite, négatif = gauche.
- Dans un virage à droite, la droite est l'intérieur ; dans un virage à gauche, la gauche est l'intérieur.
- Si l'attaquant est à l'intérieur et déjà significativement à hauteur avant le point de corde, le pilote extérieur doit laisser un espace utilisable.
- Laisser cet espace ne signifie pas céder la position. Les deux voitures peuvent continuer côte à côte.

## Limites de données
V92/V155 détectent déjà les duels et leur ordre longitudinal, mais le flux V157/V158 ne transporte actuellement qu'une erreur latérale non signée (distance à la trajectoire), pas le côté gauche/droite. V86 ne publie pas encore de snapshots intra-tour. V374 est raccordé au contrat de télémétrie : V158 transporte désormais un décalage latéral signé optionnel, V157 le conserve et l'adaptateur V92 le transmet sans le confondre avec l'erreur latérale non signée. Des tests de non-régression couvrent ce trajet. Cependant V86 ne produit toujours pas de snapshots intra-tour ni de positions latérales : le raccordement de contrat ne constitue donc pas une activation live.

Le booléen d'engagement avant le point de corde doit provenir d'une observation runtime fiable. Aucun seuil de longueur de voiture, aucune position, aucun angle et aucune donnée ne sont inventés ici.

## Validation
`PYTHONPATH=V374:V158:V157:V92 python -m unittest discover -s V374 -p 'test_*.py' -v`

Les tests couvrent les virages à gauche et à droite, les deux côtés, l'engagement insuffisant et l'ambiguïté sur la ligne centrale.


## État du raccordement (V374)
- V158 → V157 → V92 : le champ `lateral_offset_m` signé est propagé, avec `None` conservé comme absence de donnée.
- `lateral_error_m` reste une distance d'erreur non négative ; il n'est jamais réutilisé comme signe gauche/droite.
- La classification V374 refuse les offsets non finis.
- Limites restantes avant activation sportive : producteur de snapshots intra-tour dans V86, orientation gauche/droite de chaque fenêtre de virage, et preuve longitudinale de l'engagement avant le point de corde. Aucun de ces éléments ne doit être fabriqué par défaut.
