# V376 — scénarios déterministes de dépassement

## Objectif
V376 met en situation le contrat V374 sur deux géométries réelles déjà présentes dans le calendrier : Imola (84 points) et Hockenheim (914 points). Il recherche un virage non rectiligne dans chaque ligne centrale source, détermine son sens local via V375, puis place explicitement l'attaquant à l'intérieur et le défenseur à l'extérieur.

## Ce que les tests vérifient
- Le sens de circulation des deux sources est validé par le registre V375.
- Un virage réel est trouvé dans chaque géométrie ; aucun virage n'est codé en dur.
- À engagement confirmé, l'attaquant intérieur déclenche l'obligation de laisser un espace.
- Cette obligation ne force pas le défenseur à céder la position ; les deux voitures peuvent rester côte à côte.
- Sans preuve d'engagement, aucune obligation d'espace n'est déclenchée.
- L'absence de largeurs source à Imola reste explicitement absente ; Hockenheim conserve ses largeurs source.

## Limites importantes
C'est un test de cohérence géométrie → côté intérieur/extérieur → décision sportive. Ce n'est pas encore une simulation physique de deux voitures : il n'existe ici ni trajectoire dynamique de l'adversaire, ni enveloppe de collision, ni mesure longitudinale d'engagement. Le booléen d'engagement est un paramètre de scénario de test, pas une télémétrie live. Les largeurs source ne sont pas assimilées à des limites FIA homologuées.

## Exécution
`PYTHONPATH=V376:V375:V374:V362:V360:V357 python -m unittest discover -s V376 -p 'test_*.py' -v`

## Complément — preuve d'engagement issue de télémétrie synchronisée

Le module `runtime_engagement_evidence_v376.py` produit désormais l'entrée d'engagement V374 à partir de deux flux de télémétrie synchronisés :
- les deux voitures doivent avoir un franchissement interpolable du point de corde ;
- une observation horodatée commune doit exister avant les deux franchissements ;
- les deux offsets latéraux signés doivent être disponibles ;
- l'écart longitudinal mesuré est comparé à un seuil `max_longitudinal_gap_m` fourni explicitement par l'appelant ;
- l'évidence mesurée est transmise à la fonction de décision V374 inchangée.

En cas d'absence de synchronisation, de position latérale ou de franchissement fiable, le module renvoie `None`. Il ne remplace jamais une donnée manquante par zéro. Le seuil d'engagement n'est pas fixé ici : il reste à valider dans les règles du jeu. Les tests utilisent des données synthétiques de contrat, et ne constituent pas une télémétrie de course réelle.

### Vérification de bout en bout V161 → V165 → V157 → V92 → V374

Un test supplémentaire construit un run synchronisé à 18 voitures, injecte les profils latéraux signés via V165, convertit le flux V157 en échantillons V92, puis fait produire à V376 l'évidence longitudinale avant le point de corde. Le test vérifie que cette évidence atteint la règle V374 sans modifier cette dernière.

Ce test valide le raccordement des contrats sur un run de simulation fourni. Il ne prouve pas encore que V161 calcule lui-même les trajectoires latérales : celles-ci restent des profils explicites fournis au pont V165.
