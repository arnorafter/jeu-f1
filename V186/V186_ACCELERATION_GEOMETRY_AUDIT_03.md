# V186 — audit des drapeaux géométriques de traction et des fenêtres post-virage (diagnostic 03)

Date : 22/12/2026
Source inspectée : `Calcul_geometrie_portions_18_circuits_v1.xlsx`, onglets `Portions successives` et `Méthode et limites`. Les données sont lues telles quelles ; aucune règle V178 n'est modifiée.

**Statut : audit de la géométrie uniquement. Ce document ne valide aucun volume télémétrique.**

## Découverte importante : les drapeaux traction ne sont pas des mesures de télémétrie

L'onglet `Méthode et limites` définit explicitement :
- courbure calculée sur la centerline après lissage gaussien d'environ 18 m ;
- classification provisoire par rayon : rapide 250–1 000 m, moyen 80–250 m, lent <80 m ;
- `Relance/traction présente` : zone géométrique indicative de 120 m en aval de points de rayon <100 m ;
- ce drapeau n'est **pas** une mesure d'accélérateur.

Conséquence : le champ `Relance/traction présente` ne peut pas être utilisé comme vérité terrain pour affecter directement une distance à la caractéristique « relance ». Il est un masque géométrique indicatif, avec une définition différente de la règle candidate V178 (fenêtre de 120 m après le virage moyen, rayon 80–250 m, accélération lissée positive et accélérateur ≥95 %).

De même, `Freinage présent` est une zone indicative de 160 m en amont de points de rayon <100 m, et non un freinage réellement mesuré.

## Comptage des portions des trois circuits témoins

| Circuit | Portions | Virages lents (<80 m) | Virages moyens (80–250 m) | Drapeau traction « Oui » |
|---|---:|---:|---:|---:|
| Canada | 85 | 11 | 26 | 52 |
| Japon | 101 | 11 | 32 | 68 |
| Autriche | 69 | 8 | 19 | 31 |

Le nombre de portions marquées « traction » ne constitue donc pas le nombre de relances réelles : ces marqueurs proviennent d'une construction géométrique en aval des zones de rayon <100 m.

## Test de fenêtres géométriques (contrôle de cohérence, pas reproduction V178)

En prenant pour chaque portion la distance depuis la fin de la portion précédente du type d'ancrage et en retenant les portions à moins de 250 m après un virage lent ou à moins de 120 m après un virage moyen :

| Circuit | Après virage lent : portions / distance | Dont traction « Oui » | Après virage moyen : portions / distance | Dont traction « Oui » |
|---|---:|---:|---:|---:|
| Canada | 52 / 2 279,3 m | 43 / 1 689,4 m | 61 / 2 623,3 m | 50 / 1 978,3 m |
| Japon | 58 / 2 418,9 m | 54 / 2 143,9 m | 75 / 3 522,9 m | 60 / 2 567,9 m |
| Autriche | 44 / 2 167,8 m | 32 / 1 513,2 m | 42 / 2 058,2 m | 30 / 1 403,7 m |

Ce comptage est un contrôle géométrique simple sur les portions successives, non un calcul des six caractéristiques. Il montre que des fenêtres géométriques existent sur Canada et Japon. Il ne contredit donc pas le zéro V178 : ce zéro porte sur les intervalles télémétriques qui satisfont simultanément accélération lissée positive et accélérateur moyen ≥60 %, après affectation exclusive et priorités. Le comptage géométrique seul ne peut pas établir ces conditions.

## Diagnostic sur la divergence du prototype

Le prototype précédent attribuait 4 516,1 m de « sortie de virage » au Canada et 2 941,3 m au Japon, alors que V178 rapporte zéro. L'audit identifie une source de confusion possible : les champs de traction du classeur décrivent une proximité géométrique avec des courbes serrées, pas la condition V178 d'accélération positive et d'accélérateur moyen dans une fenêtre post-virage déterminée.

Cela ne suffit pas à expliquer tout l'écart. Il faut encore contrôler :
1. le point exact de départ de la fenêtre (fin de l'ancrage, fin de la portion, ou point géométrique de rayon) ;
2. le calcul de l'accélération lissée à partir de la vitesse, avec timestamps irréguliers ;
3. la moyenne de throttle sur l'intervalle physique, pas seulement la valeur d'un échantillon ;
4. l'affectation exclusive et la priorité freinage → virage → accélération ;
5. le traitement circulaire du dernier segment vers le premier du tour.

## Décision

- Ne pas réutiliser les drapeaux `Relance/traction présente` comme étiquettes de relance télémétrique.
- Ne pas modifier les seuils V178 (250 m, 120 m, 60 %, 95 %) ni le seuil de freinage gelé.
- Refaire le calcul des zones post-virage à partir de l'abscisse curviligne et de l'ancrage géométrique, puis évaluer les signaux lissés intervalle par intervalle.
- Aucun volume d'accélération n'est promu ; les références V178 restent intactes.
- Aucun calcul pilote, aucune modification V4 et aucun travail sur Qualifications.
