# V91 — compteurs de tours individuels et intégration Safety Car

## Bloc livré
V91 conserve la simulation physique V86 dans une nouvelle version non destructive et ajoute un état de progression individuel par voiture. À chaque fin de tour de simulation, les temps de franchissement cumulés de chaque voiture sont comparés à l'horloge de course du leader. Seuls les franchissements déjà effectués à cet instant sont crédités. Le classement est ordonné d'abord par tours réellement accomplis, puis par temps.

Le champ `lap` reste l'index de l'itération de simulation. `completed_laps` compte les franchissements individuels déjà réalisés à l'horloge commune de simulation. `progress_laps` ajoute une fraction de progression entre le dernier et le prochain franchissement, interpolée à partir des temps de tour cumulés. Le classement et la détection des retardataires utilisent cette progression continue : une voiture à quelques dixièmes de la ligne n'est pas faussement marquée comme retardataire, tandis qu'une différence d'au moins un tour complet l'est.

## Raccordement
- Le résultat V91 fournit 18 compteurs individuels dans chaque snapshot.
- Le pont V89 reçoit désormais `completed_laps` quand il est disponible, tout en conservant la compatibilité des tests et anciens snapshots qui ne disposent que de `lap`.
- La session V91 raccorde deploy, formation de file, décision explicite de libération des retardataires, rentrée Safety Car et restart.
- La décision de libérer les retardataires reste explicite ; aucun automatisme sportif n'est inventé.
- Aucun VSC, aucune géométrie de piste, aucune vitesse spatiale de Safety Car et aucune nouvelle règle de dépassement ne sont ajoutés.

## Validation
Les tests V91 créent un cas déterministe avec un pilote nettement plus lent afin de vérifier qu'il est réellement un tour derrière à l'horloge du leader, puis vérifient que le contrôleur V87 identifie et traite ce pilote via le pont V89.

## Limites
Les compteurs et la fraction de progression sont une reconstruction temporelle à partir des temps de franchissement simulés ; ce n'est pas une télémétrie de distance spatiale. La fraction n'est fiable que dans le modèle de temps par tour de V91 et ne prétend pas remplacer des positions GPS ou une géométrie de piste réelle. La compression du peloton, la distance à la Safety Car, la vitesse de neutralisation, la procédure de restart physique, les collisions et les dépassements géométriques restent hors périmètre. Les paramètres numériques exploratoires de V40/V41 ne sont pas recalibrés.

Aucune règle sportive, note, pondération, constante validée, valeur de voiture ou coefficient validé n'est modifié. V86 à V90 restent conservés.


## V282 — correction tactique du carburant par voiture

V91 lit maintenant la note `tactics` du profil V51 et crée une configuration physique propre à chaque voiture, en ne modifiant que `fuel_burn_kg_per_km`. Le multiplicateur validé `1 + (75 - tactics) / 100` agit sur le burn calculé pour la marge de tours et sur la consommation physique réelle transmise à V40 à chaque tour. Les autres paramètres physiques, notes, coefficients et chronos restent inchangés.

Le test V282 simule 18 profils officiels et vérifie le burn réel individuel du premier tour contre la note tactique de chaque pilote.


## Affinités pilote/circuit — règle unique

La règle de chronométrage d'affinité est exclusivement la répartition du gain ou malus validé par tour en trois tiers égaux. Le moteur reçoit directement la valeur par tour et la répartit en trois contributions identiques. Un gain positif est retranché au temps de tour ; un malus négatif l'augmente. Les tours de formation n'appliquent aucun effet. Aucun calcul alternatif n'est utilisé.
