# V314 — comparaison des contrats méthodologiques

V314 extrait et compare les règles écrites dans les manifests V177/V178 et dans le code de replay V183.

Constats :
- V178 et V183 broad ont les mêmes seuils géométriques d'accélération : rayon <80 m, zone 250 m, accélération positive et throttle moyen >=60 % ; relance rayon 80–250 m, zone 120 m et throttle >=95 %.
- V183 ajoute explicitement un garde-fou de freinage : au moins 50 % des échantillons de la fenêtre centrée avec frein >0.
- Les fenêtres de lissage (0,75–1,25 s) et l'écart maximal interne (0,75 s) sont communs.
- Les périmètres se recoupent sur Canada, Japon et Autriche.

Conclusion technique : le changement de contrat d'accélération broad ne peut pas expliquer les écarts V178/V183, car il est identique. Le filtre frein actif supplémentaire de V183 peut affecter les catégories de freinage et, par priorité d'affectation, les volumes ensuite attribués aux virages et à l'accélération. C'est une piste algorithmique concrète à tester, pas encore une cause prouvée : les sources de télémétrie et les échantillons de tours doivent aussi être strictement identiques pour isoler son effet.

Aucun chrono pilote, aucune note, aucun coefficient et aucune règle de jeu ne sont calculés ou modifiés. V314 reste diagnostic.
