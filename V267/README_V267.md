# V267 — simulation physique des essais libres

## Ce qui tourne réellement

- Trois séances indépendantes de 60 minutes.
- Les 18 pilotes et les six écuries sont simulés à chaque séance.
- Chaque pilote utilise le chrono de base de son écurie fourni par V132, puis les écarts physiques V40/V41.
- Le réglage choisi est comparé en interne aux cibles approuvées V244/V251. Le malus linéaire V237 est appliqué à chaque tour ; aucune cible ni décomposition n'est renvoyée au joueur.
- L'orientation course/qualification sélectionne la bonne cible moteur.
- Le carburant est embarqué au départ et consommé par le modèle V40. Les choix 10/25/50/100 % restent privés.
- Les pneus tendres, medium et durs sont simulés ; leur composé est affiché dans le classement public.
- Le classement est celui du meilleur tour de chaque pilote sur la séance, avec les 18 positions et les écarts au meilleur temps.
- Les 15 pilotes adverses reçoivent des choix déterministes mais imparfaits via V254. Leur orientation, carburant, programme et réglages restent cachés.
- La base chronométrique est celle de l'écurie/circuit V132 ; le profil pilote agit déjà sur la gestion des pneus et les décisions. Aucun bonus brut de vitesse pilote n'est ajouté tant qu'une calibration validée ne le justifie.

## Référence de carburant

Le modèle V40 contient un taux de consommation et une pénalité de masse, mais aucune capacité de réservoir. Pour éviter d'inventer une capacité en kilogrammes, V267 définit désormais, pour chaque GP, une charge de référence calculée à partir de la distance officielle de course de ce tracé, augmentée de deux tours de réserve déjà admis dans les règles. Le modèle V40 applique ensuite le facteur de charge moteur et le mode Normal. Les pourcentages choisis sont appliqués à cette charge de référence. Ce n'est pas présenté comme une capacité de réservoir mesurée.

## Limites explicites

- V132 ne dispose pas encore d'ancre chronométrique approuvée pour Hockenheim et Nürburgring. Ces deux manches restent dans le calendrier officiel de 18 GP, mais la simulation d'essais y est bloquée plutôt que de fabriquer un chrono.
- Le moteur physique V40/V41 de cette branche est sec uniquement. Les pneus intermédiaires et pluie restent sélectionnables dans l'interface historique, mais V267 bloque leur simulation jusqu'à l'intégration de leur modèle physique.
- Les trois pilotes de l'écurie du joueur partagent le même jeu de huit réglages par séance ; les cinq écuries adverses utilisent leurs propres estimations V254.
- Pas de ravitaillement ni de passage aux stands pendant cette première simulation d'essais.
- Le programme technique sert à la progression des informations ingénieur V236 ; il ne reçoit pas de bonus chronométrique inventé.
- Le modèle V132 conserve ses vitesses de portions provisoires et ses limites de calibration ; V267 ne les modifie pas.

## Vérification

Les tests V267 couvrent le moteur V40, la consommation/masse, les trois séances, les quatre niveaux de carburant, les 18 pilotes, la confidentialité des données, les pneus bloqués et les deux circuits sans ancre.


## Résultat CI

Régression V86 : 529 tests réussis, 1 ignoré, 30 sous-tests réussis. Audit GPS V198 réussi. Workflows V235 et V236 réussis.
