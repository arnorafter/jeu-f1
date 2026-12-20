# V126 — contrat du moteur d'incidents en course

## Livraison

V126 ajoute une frontière d'intégration entre les observations d'incidents
produites pendant une simulation, une politique explicite de décision Safety
Car et la boucle physique événementielle V101.

À chaque frontière de tour :
1. la source d'incidents reçoit le tour courant et le classement du tour précédent ;
2. elle renvoie les observations factuelles disponibles à cet instant ;
3. la politique Safety Car reçoit ces observations, l'état précédent de la
   neutralisation et le classement ;
4. elle renvoie une décision explicite pour le tour courant ;
5. V101 applique cette décision pendant le calcul physique des 18 voitures.

## Gouvernance des règles

Aucun générateur d'incidents de production, seuil, taux de probabilité,
durée minimale, règle de déploiement ou procédure de relance n'est défini
dans V126. Les deux dépendances sont obligatoires et fournies par l'appelant :
il n'existe aucun comportement de jeu par défaut.

Les archives V124 ne sont pas importées. Les scénarios synthétiques V125
ne sont pas importés. Ils restent respectivement des références historiques
en lecture seule et des fixtures de QA.

## Limites restantes

Cette livraison prouve le chemin d'injection et de décision dans la boucle
physique ; elle ne livre pas encore les règles de génération des incidents,
ni une politique de production approuvée. La compression spatiale du peloton,
la vitesse de Safety Car, la géométrie des dépassements et la procédure
physique de relance restent distinctes et non prétendument implémentées.

## Tests

Workflow : `.github/workflows/v126-incident-decision-contract.yml`

Les tests couvrent l'appel par tour, la transmission du classement précédent,
l'effet réel du drapeau Safety Car dans le journal physique des 18 voitures,
la validation des références d'incident et l'absence de mutation de la
configuration source.
