# V382 — vérification longitudinale du dépassement

V382 vérifie le résultat longitudinal d'une manœuvre après le suivi latéral V380.
Il mesure le gain relatif de l'attaquant à partir des flux de distance réels
fournis par la simulation, en tenant compte du bouclage du circuit.

Trois paramètres restent explicitement fournis par l'appelant :
- déficit longitudinal initial de l'attaquant ;
- écart longitudinal maximal accepté pendant la phase côte à côte ;
- avance minimale exigée à la fin de la phase de sortie.

Le résultat indique séparément si la phase côte à côte respecte son seuil, si
l'attaquant possède l'avance demandée à la sortie, et si les deux critères sont
simultanément satisfaits. Aucun seuil sportif ou dimension physique n'est
inventé. V382 ne remplace pas l'audit géométrique V378.
