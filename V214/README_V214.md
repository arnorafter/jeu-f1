# V214 — pont explicite tour de formation → départ

## Raccordement livré

V214 compose trois contrats existants sans les réécrire :

1. **V161** fournit les échantillons de vitesse synchronisés des 18 voitures sur une horloge explicite.
2. **V212** consomme ces échantillons, les 17 espacements réels fournis, la longueur du circuit faisant autorité et la durée maximale pour simuler un tour complet en conservant l'ordre de grille.
3. **V210** n'évalue le départ arrêté qu'après réussite du tour V212. Il conserve les cinq feux rouges, la temporisation validée, les catégories de réaction et la pénalité approuvée de 5 secondes en cas de faux départ.

Les identifiants, l'ordre de grille, la couverture des 18 voitures, la longueur du circuit fournie séparément du profil V161, la cadence et les vitesses sont contrôlées strictement. Aucune valeur manquante n'est remplacée par une valeur inventée.

## Limite importante — physique V91

Ce pont utilise un profil de mouvement V161 fourni explicitement. Il ne rend pas V161 causalement synchronisé avec V91. Le moteur V91 expose actuellement des états de carburant, pneus et moteur au niveau du tour, pas un état temporel complet permettant de reprendre la physique après la formation. V214 ne prétend donc pas préserver ni avancer ces états dans le tour de formation. Le raccordement causal à V91 reste une étape séparée et nécessaire avant de déclarer la tâche 54 terminée.

Aucune règle sportive, aucun coefficient, aucune note, aucun réglage et aucune calibration validés ne sont modifiés.
