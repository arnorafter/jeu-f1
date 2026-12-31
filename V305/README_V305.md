# V305 — audit de disponibilité de la matrice V2 18 × 18

## Objet
Contrôler les sources de demande circuit nécessaires pour reproduire l'optimisation V2 choisie, sans inventer les expositions absentes ni convertir prématurément les notes en secondes.

## Résultat de l'audit
- V174 fournit des expositions diagnostiques pour 11 des 18 Grands Prix officiels.
- Sept circuits officiels n'ont pas de ligne d'exposition V174 ; ils restent manquants, sans interpolation ni valeur par défaut.
- Les échantillons V174 sont des pilotes de télémétrie 2024, uniquement instruments de mesure ; ils ne sont jamais rapprochés des 18 pilotes du jeu.
- Couverture médiane télémétrique V174 : 84,59 % sur les 11 circuits.
- Les conditions météo de Bahreïn sont non vérifiées et Spa est mixte/non filtrable.
- Le détecteur AP d'accélération active recense 13,5 événements contre 75,25 opportunités de sortie de virage lent sur les 11 circuits, soit environ 17,9 % de capture. AP ne peut donc pas servir tel quel à une conversion stable.
- V178 apporte une validation de qualité sur sept circuits (42 tours), mais précise que les seuils et définitions d'accélération restent candidats, que la normalisation n'est pas appliquée et que seuls sept circuits sur 18 passent le contrôle qualité.

## Mapping diagnostic V174
FP → freinage fort ; FM → freinage moyen ; VR → virage rapide ; VL → virage lent ; AP → accélération après virage lent ; AM → accélération après virage rapide. Ce mapping décrit les colonnes expérimentales V174 ; il ne valide pas à lui seul la conversion de chaque volume en secondes.

## Décision technique
Le module V305 produit un audit reproductible de la couverture et des blocages. Il ne calcule aucun delta chrono et ne modifie aucun coefficient V2. La reproduction des moyennes historiques et de l'écart de 0,199 s/GP reste bloquée tant que les sept circuits manquants, l'événement AP et la relation entre événements/volumes et coefficients ne sont pas établis à partir des sources d'origine.

V2 demeure la base de travail sélectionnée. V1 n'est pas réintroduite. Aucun changement de règles sportives, de pneus, de réglages, de calendrier, de coefficients voiture ou de qualification. Q1/Q2 uniquement ; aucune Q3.
