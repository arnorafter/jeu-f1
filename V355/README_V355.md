# V355 — projection contrôlée de la file Safety Car

## Livraison

V355 relie un snapshot V91 authentique (18 lignes de classement au même tour) à la machine de contrôle V87. Les valeurs V91 de progression fractionnaire et de temps écoulé sont transmises sans transformation à l'ordre V87. La sortie conserve l'ordre, le tour source, les 18 identifiants, les progressions et les temps.

## Ce qui est désormais vérifié

- présence des 18 voitures exactement une fois ;
- cohérence du numéro de tour du snapshot ;
- validation des identifiants, progressions et temps finis ;
- ordre de file déterministe selon la progression V91, puis le temps écoulé ;
- état logique de file V87 et conservation des identifiants.

## Limites explicites

C'est une projection de contrôle, pas une simulation physique de Safety Car. V91 ne fournit pas de position spatiale sur le circuit ni de modèle de vitesse Safety Car. V355 ne calcule donc ni distance réelle entre voitures, ni vitesse de rattrapage, ni compression des intervalles, ni réordonnancement physique au restart. Il n'ajoute pas non plus de règles de dépassement, de libération des retardataires ou de durée de neutralisation.

Les statuts et paramètres manquants recensés par V354 restent bloquants. Aucun coefficient, règle, chronométrage ou résultat historique n'est modifié. Aucune VSC.

## Tests

`python -m unittest discover -s V355 -v`

Six tests couvrent l'intégrité de la grille, l'ordre, les égalités, les entrées invalides et la limite logique/physique.
