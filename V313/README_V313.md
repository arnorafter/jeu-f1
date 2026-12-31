# V313 — audit d'équilibrage chronométrique pilote × circuit

Date : 31/12/2026  
Branche : `audit/equilibrage-chronometrique-v313`  
Base de comparaison : `feature/v329-v118-race-distance-contract-guard`

## Objet

Auditer ensemble (1) les 18 profils pilotes sur les 18 GP, (2) le recalibrage des six coefficients, (3) le traitement des événements d'accélération AP/AM, (4) la réconciliation avec le résultat historique V2 de 0,199 s/GP.

Aucune note pilote, aucune règle sportive, aucun paramètre moteur/châssis et aucun coefficient de production ne sont modifiés par ce rapport. Les tests de recalibrage sont hors production.

## 1. Audit des 18 pilotes × 18 GP

Base V311 avec coefficients V2 et expositions V310 :

- 324 combinaisons pilote-GP.
- Jenson Button est P1 sur les 18 GP (18 victoires dans le classement pilote isolé).
- Kimi Antonelli est P18 sur les 18 GP (18 dernières places).
- Alain Prost est P2 sur les 18 GP.
- Mika Häkkinen reste P3-P5 ; Nelson Piquet P3-P4.
- Damon Hill est P8-P10 sur les 18 GP : piège de milieu de grille.
- Räikkönen est P8-P13 sur 17 GP ; Russell P9-P13 sur 17 GP.
- Le classement pilote isolé ne constitue pas un résultat de course complet (voiture, réglages, stratégie et incidents non inclus), mais il révèle un biais intrinsèque incontestable dans la conversion pilote.

Cumul des deltas sur 18 GP : Button -4,322210 s ; Antonelli +3,330188 s ; amplitude 7,652398 s.

## 2. Recalibrage testé

Deux familles de tests ont été exécutées sans toucher aux notes :

1. Substitution des coefficients V4 : les extrêmes restent Button P1 sur 18 GP et Antonelli P18 sur 18 GP. Réduire les coefficients ne corrige donc pas le biais de rang.
2. Recherche exploratoire de coefficients positifs, somme conservée à 0,009 s par point et événement, avec bornes individuelles. Une solution peut réduire l'amplitude cumulée, mais elle concentre encore les podiums sur quatre profils et laisse plusieurs pilotes sans aucun podium, avec des pilotes toujours relégués. Cette solution est rejetée : minimiser uniquement l'amplitude cumulée n'est pas un critère d'équilibre sportif suffisant.

Conclusion : aucun nouveau vecteur de coefficients n'est validé. Le problème ne peut pas être corrigé proprement par une optimisation à six coefficients seule. Il faut d'abord intégrer le facteur d'affinité pilote-circuit déjà prévu dans les règles (6 circuits favoris, 6 neutres, 6 défavorables par pilote), puis réoptimiser sur les classements des 18 GP et les cumuls. La neutralité 75 et toutes les notes sont conservées.

## 3. AP / AM — modèle d'événements

Constat V310 : le détecteur AP renvoie des expositions de 0 à 2,5 événements/tour, alors que le nombre d'opportunités de sortie de virage lent est disponible séparément et varie de 3 à 16. Plusieurs circuits ont zéro AP détecté, ce qui ne signifie pas qu'ils n'ont aucune phase d'accélération.

Test de cohérence : remplacer uniquement l'exposition AP détectée par `slow_corner_exit_opportunities_per_lap`, en gardant les coefficients V2 et AM V310, fait passer l'amplitude cumulée de 7,652398 s à 4,843182 s. Le classement reste toutefois déséquilibré (Button gagne 14 GP, Alonso termine dernier 10 fois, Antonelli reste dans les trois derniers sur 18 GP).

Décision de modélisation proposée pour la prochaine version : AP = opportunités de remise des gaz après virage lent (proxy événementiel de gameplay) ; AM = phases de maîtrise/gestion de l'accélération conservées séparément. Il ne faut ni exiger une précision au centimètre ni assimiler AP et AM à une seule variable. Le proxy AP est plus cohérent que le signal AP brut actuel, mais il n'est pas encore intégré en production car il ne suffit pas à rétablir l'équilibre.

## 4. Réconciliation historique V2 — 0,199 s/GP

Le fichier de travail historique `Optimisation_coefficients_v2_18_pilotes_18_circuits.xlsx` n'est pas présent dans la Library ni dans le dépôt. V304 conserve les moyennes historiques annoncées et la cible d'amplitude 0,199 s/GP, mais précise que le calculateur isolé ne les reproduit pas.

La matrice V310 actuelle (11 circuits V174, 5 V309, 2 V308) n'est pas la matrice d'exposition historique V2. L'appliquer aux coefficients V2 produit 7,652398 s cumulés sur 18 GP, soit environ 0,4251 s/GP, et ne peut donc pas servir de preuve de reproduction du 0,199 historique.

La réconciliation est documentée, mais le chiffre de 0,199 s/GP reste une référence historique non reproduite, pas un résultat recalculé. Il serait incorrect de fabriquer une matrice historique ou de présenter une optimisation actuelle comme le classeur V2 retrouvé.

## 5. Conditions nécessaires pour clore proprement

- Récupérer la matrice d'exposition par trait et par circuit qui a réellement servi à l'optimisation V2, ou reconstruire explicitement une nouvelle matrice de gameplay documentée.
- Raccorder les 18 profils d'affinité pilote-circuit (6 favoris, 6 neutres, 6 défavorables) au calcul pilote × GP.
- Remplacer AP brut par le proxy d'opportunités de sortie de virage lent dans le banc de test, garder AM distinct.
- Réoptimiser les coefficients avec un objectif multi-critères : amplitude saisonnière, diversité des vainqueurs/podiums, absence de pilote condamné au fond ou au milieu de grille, et cohérence des forces par circuit. Ne pas imposer artificiellement une distribution de victoires.
- Vérifier les 324 résultats et les tests avant tout raccordement au moteur de course.

## Statut

**Audit réalisé ; recalibrage final non validé ; aucune modification de production.** La recherche montre précisément pourquoi un simple ajustement des six coefficients serait trompeur. La prochaine étape technique indispensable est l'intégration des affinités pilote-circuit et du proxy AP dans un banc d'essai versionné, puis un nouvel essai de calibration.
