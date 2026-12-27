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


## Inventaire historique complémentaire — sous-périmètre séparé

Le même répertoire V126 contient aussi un validateur distinct des références
historiques de qualifications Hockenheim 2019 et Nürburgring 2020, ainsi que
des deux vues Monaco 2024. Ce validateur ne participe pas à la génération
d'incidents ni à la décision Safety Car.

- Hockenheim 2019 : 20 lignes de qualifications.
- Nürburgring 2020 : 20 lignes de qualifications.
- Monaco 2024 : les deux vues proviennent d'un même fonds source ; elles ne
  doivent pas être comptées comme deux sources indépendantes.
- Monaco reste hors du calendrier approuvé de 18 GP.
- Les sources ne fournissent ni secteurs ni télémétrie continue ; les temps
  manquants restent nuls.
- Aucune calibration physique, modification de règle ou de coefficient n'est
  autorisée à partir de ces données.

Les tests du contrat incidents/Safety Car et ceux de l'inventaire historique
sont séparés. Le workflow commun V126 valide actuellement 13 tests au total : 5 tests du contrat incidents/Safety Car et 8 tests de l'inventaire historique. Le run le plus récent est le 50671507570 (success), sur le commit main 525c0179c2307f095bab193f71f8a13dad6317e4.


## Normalisation des archives de qualification — V268

Les 40 résultats historiques Hockenheim 2019 et Nürburgring 2020 conservent
leurs circuits, saisons, équipes, pilotes, positions, temps et attributions
de source. Les libellés de phase des séances ont été retirés de l'inventaire
dérivé : ils ne constituent pas une règle du jeu et ne doivent pas être
réintroduits dans ses écrans, contrats ou données. Le jeu conserve uniquement
le format de qualification validé en deux phases, Q1 et Q2.

Aucun temps ni classement n'a été recalculé. Le temps manquant de Hockenheim
reste nul. Ces références restent en lecture seule et ne servent pas à calibrer
la physique ou les coefficients.
