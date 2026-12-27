# V284 — règle de qualification et chronométrage en trois secteurs

## Règle pilote intégrée dans le code
- Note neutre : 75.
- 24 points d'écart : 0,200 seconde par tour.
- Coefficient : 0,200 / 24 = 0,008333333… seconde par point.
- Formule : (75 - note) × (0,200 / 24) seconde par tour.
- Effet limité à Q1 et Q2 ; aucun effet en essais libres, Q3 ou course.
- Exemple : note 90 = −0,125 s/tour ; note 60 = +0,125 s/tour.

## Répartition en trois secteurs
Le delta total du tour est réparti au prorata des trois temps de référence fournis. Pour 20 s / 40 s / 20 s et un gain de 0,125 s, les secteurs gagnent respectivement 0,03125 s / 0,0625 s / 0,03125 s. Les temps cumulés S1, S2 et S3 sont également produits.

Le module refuse les secteurs manquants, non positifs ou non finis. Il ne fabrique pas de proportions propres à un circuit : les trois temps de référence doivent provenir d'une mesure ou d'une donnée validée.

## Limite d'intégration à ne pas masquer
V284 fournit et teste le calcul métier réutilisable. Le dépôt ne contient pas encore un simulateur de qualification Q1/Q2 branché au parcours de lancement : V187 ne fait que transférer un classement qualificatif déjà calculé vers la grille. Les secteurs mesurés ne sont pas encore disponibles pour les 18 circuits dans le parcours de simulation. Il reste donc à raccorder le module au futur moteur de séances et à constituer les trois temps de référence validés par circuit avant de prétendre afficher des partiels réels dans FP1–FP3 et Q1–Q2.

Aucune ancienne version n'est écrasée ; aucun coefficient autre que celui de la caractéristique Qualifications n'est modifié.
