# V262 — détail vérifiable des temps d'arrêt au stand

## Livraison

L'écran de Grand Prix affiche maintenant, pour chaque arrêt du pilote joueur, les deux composantes chronométriques réellement enregistrées par le moteur V101 :

- perte de temps dans la voie des stands ;
- durée du changement de pneus ;
- perte totale, égale à la somme des deux composantes.

Le composé précédent, le composé monté et le tour de l'arrêt sont également affichés. Les valeurs proviennent directement de chaque événement de stand V101 ; aucun temps moyen ou temps fictif n'est ajouté.

## Préservation des règles

La séparation entre temps de voie des stands et temps de changement de pneus est conservée. Aucun coefficient, barème, durée, stratégie ou paramètre sportif validé n'est modifié.

## Tests

Le test de session réelle à 18 voitures vérifie qu'un arrêt planifié au tour 2 est visible dans l'état final, que la perte voie des stands reste égale à la valeur de configuration, que le changement de pneus est positif et que la perte totale correspond à la somme des deux durées.

Commande de régression ciblée :

`python -m pytest -q V260/test_live_lap_control_v260.py V261/test_live_race_session_v261.py V111/test_f1_web_service_v111.py`

La validation effective est celle du workflow GitHub Actions déclenché sur cette branche.
