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
- CI V393 run 53101425980 : success sur le HEAD initial de la géométrie V393.
- CI V394 run 53101635432 : success sur le commit `cb07422842c424caea6039210d8b0f61e50c9ae9`. Tests géométrie V393, chargement des données réelles V394, intégration Monza, régressions V392/V391/V390/V389/V387/V385 et compilation V377–V394 tous réussis.

## Limites — pas de faux achèvement
- Le dépôt contient maintenant un pack de 17 lignes médianes TUMFTM épinglées à un commit précis, avec largeurs droite/gauche et statut qualité par circuit. V136 n'accepte que Austin et Monza pour un usage pilote ; 14 circuits restent non audités, Abu Dhabi est rejeté et Imola manque.
- V394 fournit un chargeur fail-closed : seuls Austin et Monza se chargent par défaut. Les circuits non audités nécessitent un opt-in de recherche explicite ; Abu Dhabi et Imola restent bloqués.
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


## Données de circuit ajoutées — V394
- 17 fichiers de centreline et de largeur de piste issus de TUMFTM/racetrack-database, commit `e59595d1f3573b30d1ded6a08984935b957688e0`, avec notice LGPL-3.0 et attribution.
- Les longueurs recalculées depuis les points et le segment de fermeture ont été contrôlées : fermeture voisine de 5 m sur chaque source, cohérente avec l'échantillonnage amont.
- Austin et Monza sont les seuls circuits acceptés pour pilote selon V136. Les autres 14 sont marqués non audités ; Abu Dhabi est rejeté ; Imola n'est pas dans la source.
- Test d'intégration : le centreline Monza chargé est passé dans l'audit duel V393 avec 18 flux synchronisés ; test et régressions CI verts.
- Cela établit le chemin technique pour deux circuits pilotes, pas la validation générale des 18 circuits ni le branchement au moteur de course.


## V395 — raccordement au scénario de dépassement — 1 janvier 2027
- Nouveau wrapper V395 : exécute un scénario V385, charge le circuit avec le contrôle qualité V394, puis audite les deux voitures dans le repère XY V393.
- V393 utilise maintenant aussi les largeurs droite/gauche explicites du centreline pour calculer la marge minimale de carrosserie aux limites de piste. Si les largeurs sont absentes, l'état piste reste `None` (inconnu), jamais supposé valide.
- Les limites de piste tiennent compte de la projection de la carrosserie orientée sur la normale locale. Un test avec le centreline Monza signale correctement une voiture décalée de 20 m comme hors limites ; l'autre voiture reste dans la piste.
- Test d'intégration V395 : scénario de dépassement exécuté à travers V385 → V394 → V393 sur Monza, circuit pilote accepté. Les circuits non audités restent refusés par défaut.
- GitHub Actions run 53101815145 : completed / success sur HEAD `6004da8c704bda05b22f6a3b1540e8842f0d524f`. Tests V393/V394/V395, régressions V392/V391/V390/V389/V387/V385 et compilation V377–V395 réussis.
- V395 reste un pipeline de validation de scénario, pas encore un branchement au moteur de course actif ni une règle de priorité/responsabilité. La validation générale des 18 circuits demeure ouverte.
