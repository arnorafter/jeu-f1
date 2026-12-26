# V218 — orchestration complète avec registre d'incidents

V218 compose V216 (tour de formation physique V91, vérification cinématique V212/V214, départ V210, reprise des snapshots V215, course et classement V211/V95) avec V217 (registre des incidents explicitement observés).

Le registre V217 est attaché au résultat de la course exécutée. Il conserve les faits externes, mais n'intervient pas dans la physique, le chrono, les pénalités, le classement ni les points.

## Contrat

- Exactement 18 voitures et la grille V187 officielle.
- Même procédure de départ V210 produite par V216.
- Les observations d'incidents sont fournies explicitement par l'appelant ; aucun événement aléatoire n'est créé.
- Une observation invalide ou associée à une voiture inconnue fait échouer la demande ; elle ne modifie pas silencieusement le résultat de course.
- Le classement et les pénalités restent exactement ceux calculés par V216/V211/V95.

## Limite

Aucune probabilité d'incident, taxonomie exhaustive ou matrice de conséquences n'est validée. V218 n'applique donc aucune sanction, abandon, neutralisation ou tour supplémentaire. La tâche 54 reste partielle jusqu'à validation des règles manquantes et d'une intégration physique synchronisée intra-tour.
