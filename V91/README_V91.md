# V91 — compteurs de tours individuels et intégration Safety Car

## Bloc livré
V91 conserve la simulation physique V86 dans une nouvelle version non destructive et ajoute un état de progression individuel par voiture. À chaque fin de tour de simulation, les temps de franchissement cumulés de chaque voiture sont comparés à l'horloge de course du leader. Seuls les franchissements déjà effectués à cet instant sont crédités. Le classement est ordonné d'abord par tours réellement accomplis, puis par temps.

Le champ `lap` reste l'index de l'itération de simulation. Le nouveau champ `completed_laps` est le compteur individuel de tours crédités à l'horloge du leader. Les deux notions ne sont pas confondues.

## Raccordement
- Le résultat V91 fournit 18 compteurs individuels dans chaque snapshot.
- Le pont V89 reçoit désormais `completed_laps` quand il est disponible, tout en conservant la compatibilité des tests et anciens snapshots qui ne disposent que de `lap`.
- La session V91 raccorde deploy, formation de file, décision explicite de libération des retardataires, rentrée Safety Car et restart.
- La décision de libérer les retardataires reste explicite ; aucun automatisme sportif n'est inventé.
- Aucun VSC, aucune géométrie de piste, aucune vitesse spatiale de Safety Car et aucune nouvelle règle de dépassement ne sont ajoutés.

## Validation
Les tests V91 créent un cas déterministe avec un pilote nettement plus lent afin de vérifier qu'il est réellement un tour derrière à l'horloge du leader, puis vérifient que le contrôleur V87 identifie et traite ce pilote via le pont V89.

## Limites
Le compteur est une reconstruction temporelle des franchissements de ligne à l'horloge du leader, pas un modèle spatial de position sur circuit. La compression du peloton, la distance à la Safety Car, la vitesse de neutralisation, la procédure de restart physique, les collisions et les dépassements géométriques restent hors périmètre. Les paramètres numériques exploratoires de V40/V41 ne sont pas recalibrés.

Aucune règle sportive, note, pondération, constante validée, valeur de voiture ou coefficient validé n'est modifié. V86 à V90 restent conservés.
