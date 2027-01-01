# V393 — géométrie des duels dans le repère réel du circuit — 1 janvier 2027

## Problème corrigé
Les versions précédentes traitaient distance longitudinale et décalage latéral comme un plan cartésien plat. Cette approximation est incorrecte dans un virage : la normale latérale tourne avec le circuit. V393 introduit une conversion Frenet vers le plan XY à partir d'une ligne médiane explicite fournie par le circuit.

## Ce que V393 calcule
- Position XY de chaque voiture à partir de sa distance sur le tour et de son décalage latéral signé.
- Cap de chaque voiture estimé à partir de sa trajectoire XY synchronisée.
- Enveloppes rectangulaires orientées avec les dimensions explicites de chaque voiture.
- Chevauchement longitudinal, chevauchement latéral et intersection des rectangles par axes séparateurs.
- Sens du virage et voiture située le plus à l'intérieur / à l'extérieur lorsque les deux voitures sont dans le même virage. Si elles sont sur des courbures de sens différent ou sur une portion droite, le côté intérieur/extérieur reste non résolu.

## Tests
- Virage à gauche : décalage latéral négatif identifié comme intérieur selon le contrat V377 (positif = droite du sens de déplacement).
- Virage à droite : inversion vérifiée.
- Chevauchement de rectangles orientés vérifié dans le repère XY du circuit.
- Rejet des données de géométrie ou dimensions manquantes.
- CI V393 run 53101360805 : success sur le commit `bbc5872532fda9ab2f3761ce03ebc6942c5d8bec`. Le code a ensuite reçu un garde-fou additionnel sur les changements de sens de courbure ; la CI du HEAD final doit encore être confirmée.

## Limites — pas de faux achèvement
- Le dépôt ne contient pas encore de ligne médiane XY vérifiée pour les circuits du jeu. V393 exige donc ces données en entrée et ne fabrique pas de tracé.
- Le module est un audit géométrique autonome : il n'est pas encore branché au moteur de course ni à l'affichage du jeu.
- Le cap est estimé depuis les positions XY synchronisées ; aucune télémétrie de lacet n'est supposée.
- Aucun modèle de bord de piste, largeur de piste, zone de dégagement ou règle de responsabilité n'est inventé.
- Le résultat géométrique ne décide pas qui a le droit à la trajectoire, qui est fautif ou s'il faut pénaliser.

## Suite nécessaire
1. Obtenir / valider une ligne médiane XY par circuit avec sa correspondance distance-sur-tour.
2. Connecter cette géométrie au pipeline de course réel.
3. Valider des duels réalistes à deux voitures sur virages gauche, droite, épingles, chicanes et changements de courbure.
4. Seulement après cela, définir les règles de responsabilité et de sortie de piste. Aucun travail incidents/pénalités/Safety Car n'est repris avant la validation de la latéralité.

Aucun paramètre sportif, chrono, règlement validé ou résultat historique modifié. Pas de fusion, pas de déploiement, pas de facturation.
