# V216 — orchestration formation → départ → course complète

## But

V216 compose les briques validées V92, V94, V91, V214, V210 et V211 pour une grille complète de 18 voitures. Le potentiel statique V92 est appliqué une seule fois, la stratégie pneus V94 est validée avant la simulation, et le faux départ est transmis au classement officiel V95 via V211.

## Séquence exécutée

1. V91 exécute un tour physique de formation avec les vrais états V40 (pneus/carburant) et V41 (moteur).
2. V214 exécute le mouvement de formation V161 → V212 et n'évalue le départ V210 qu'après la fin du tour.
3. V216 conserve, voiture par voiture, l'écart entre la durée physique V91 et le temps de franchissement V212 à titre de diagnostic. Ces deux modèles n'ont pas besoin de produire un chrono identique à la microseconde pour représenter le même tour de formation.
4. Les états finaux physiques V91 (pneus, moteur, carburant et horloge physique) sont transmis aux 18 voitures de course via `initial_state`, `initial_fuel_kg`, `starting_compound` et `initial_engine_state`. Cette orchestration utilise les états V91 retournés par la phase de formation ; elle ne sérialise pas ces états au format snapshot V215.
5. Le chrono officiel de course démarre à zéro après le tour de formation ; le temps physique cumulé reste conservé séparément. Le tour de formation n'est pas compté dans les tours de course.
6. V91 exécute la distance de course demandée, en conservant l'ordre de grille comme départage lorsque les chronos sont égaux.
7. V211 applique exactement la pénalité approuvée de 5 secondes en cas de faux départ, puis transmet le résultat à V95 sans modifier son barème.

## Synchronisation et limite

Les deux modèles doivent décrire le même tour et utiliser la même longueur de circuit. Leurs durées calculées sont conservées dans `formation_time_deltas_s` pour diagnostic, sans seuil artificiel de blocage. V91 reste la référence pour l'évolution physique des pneus, du carburant et du moteur, calculée une fois sur le tour.

Cette architecture assume volontairement deux calculs séparés : V161/V212 pour le mouvement du convoi, V91 pour l'état physique. À la fin du tour, l'état final V91 exact des 18 voitures est transmis à la course. Aucun couplage causal à chaque pas de temps n'est nécessaire. V215 est un contrat de snapshot distinct et n'est pas appelé par ce module.

## Paramètres et règles

Toutes les vitesses, les 17 espacements, la longueur de circuit, les chronos de référence, la météo, le carburant, les stratégies et les timestamps de mouvement restent des entrées explicites. Le module n'invente aucune valeur de réglage, de réaction, de pénalité ou de règlement.

Aucune règle sportive, pondération, coefficient, calibration gelée, barème ou calendrier n'est modifié.

## Tests

Le test V216 utilise 18 profils du roster officiel et vérifie :
- une formation physique V91 et un tour cinématique V212 pour les 18 voitures ;
- l'enregistrement des écarts de durée V91/V212 sans blocage artificiel du départ ;
- la conservation de l'état pneus/carburant/moteur ;
- la séparation du temps physique cumulé et du chrono officiel ;
- la simulation des tours de course et le classement V211/V95 ;
- le refus de démarrer si les longueurs de circuit divergent.


## Évolution physique pendant la course

Pour chaque voiture et chaque tour, V91 appelle une seule fois `simulate_integrated_lap`. Cette intégration unique met à jour pneus, carburant et moteur ; le registre physique contient donc exactement une ligne par couple (voiture, tour). Un arrêt planifié intervient ensuite à la fin de ce calcul de tour : il ajoute les pertes de temps distinctes, puis remplace le composé du pneu. Il ne relance pas une seconde consommation ou usure sur le même tour. V101 conserve le même schéma par tour pour ses courses événementielles.

Le test V216 vérifie sur 18 voitures et 4 tours qu'il existe exactement 72 lignes physiques, sans doublon, et que le registre du tour d'arrêt garde l'ancien composé avant le changement.
