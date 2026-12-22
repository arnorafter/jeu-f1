# V186 — comparaison isolée des méthodes d'accélération (diagnostic 12)

Date : 22/12/2026
Périmètre : 18 tours témoins, six chacun au Canada, Japon et Autriche.

## Pourquoi ce test

Avant de mélanger géométrie, fenêtres 250/120 m et affectation exclusive, il faut isoler le calcul de l'accélération à partir de speed et des timestamps réels. Cinq méthodes sont comparées sur les mêmes données brutes :
1. gradient numérique direct de la vitesse ;
2. moyenne centrée de la vitesse sur environ une seconde, puis gradient ;
3. gradient direct, puis moyenne centrée sur environ une seconde ;
4. pente OLS locale sur la fenêtre centrée ;
5. différence arrière, puis moyenne centrée.

Les gaps supérieurs à 0,75 s sont exclus des distances d'intervalle. Les distances sont calculées avec la vitesse moyenne et la durée. Les seuils de throttle 60 % et 95 % sont conservés comme filtres diagnostiques.

## Résultats agrégés — hors fenêtres géométriques

Distance (m) des intervalles avec accélération candidate positive et throttle moyen au moins 60 % / 95 %, sur six tours :

| Circuit | Méthode | Throttle ≥60 % | Throttle ≥95 % |
|---|---|---:|---:|
| Canada | Gradient brut | 19 325 | 17 842 |
| Canada | Lissage vitesse → gradient | 18 752 | 17 277 |
| Canada | Gradient → lissage | 18 597 | 17 114 |
| Canada | OLS local | 19 171 | 17 688 |
| Canada | Différence arrière → lissage | 19 283 | 17 807 |
| Japon | Gradient brut | 23 861 | 21 913 |
| Japon | Lissage vitesse → gradient | 23 249 | 21 397 |
| Japon | Gradient → lissage | 23 298 | 21 423 |
| Japon | OLS local | 23 777 | 21 853 |
| Japon | Différence arrière → lissage | 23 692 | 21 942 |
| Autriche | Gradient brut | 18 862 | 17 867 |
| Autriche | Lissage vitesse → gradient | 18 395 | 17 428 |
| Autriche | Gradient → lissage | 18 368 | 17 390 |
| Autriche | OLS local | 18 856 | 17 877 |
| Autriche | Différence arrière → lissage | 18 820 | 17 935 |

## Conclusion

Les cinq méthodes produisent des résultats proches à l'échelle de la distance totale de six tours. Le choix de la dérivée seule ne peut donc pas expliquer les zéros V178 Canada/Japon. La sonde 10 demeure incompatible avec les références même lorsque l'ancre début/fin est changée.

La cause à rechercher en priorité est désormais l'association de la fenêtre géométrique à la bonne portion/au bon événement dans le sens de parcours, ou une étape de lissage/agrégation non décrite dans les sources V178. Il faut récupérer le générateur historique ou une table intermédiaire des événements si elle existe, plutôt que choisir arbitrairement l'une des cinq dérivées.

Ce diagnostic n'applique pas les fenêtres 250/120 m et ne produit pas de volumes V178. Les chiffres ci-dessus ne sont pas des volumes de caractéristiques. Aucun seuil, coefficient, score pilote ou règle sportive n'est modifié. Qualifications non commencée.
