# V186 — expérience isolée sur le lissage du freinage (diagnostic 02)

Date : 22/12/2026
Périmètre : 18 tours témoins Canada, Japon, Autriche. Données brutes de l'artefact V180 et centerlines du classeur géométrique.

**Statut : exploratoire. Aucun lissage candidat n'est validé. Le seuil 22,222222 m/s² reste gelé.**

## Question testée

La spécification V178 indique une fenêtre de vitesse centrée d'environ une seconde, admise entre 0,75 et 1,25 s, sans trou interne supérieur à 0,75 s. Elle ne donne pas dans le manifeste la formule numérique exacte de la décélération lissée. Deux candidats ont donc été comparés sur les mêmes échantillons :

1. **Pente OLS sur la fenêtre centrée** : régression linéaire de la vitesse (m/s) sur le temps dans la fenêtre valide.
2. **Dérivée de vitesse puis moyenne centrée sur une seconde** : dérivée numérique de la vitesse car_data, puis moyenne temporelle centrée.

Le frein actif reste défini par au moins 50 % des échantillons de la fenêtre avec brake > 0. Les intervalles restent alloués une seule fois ; les catégories de virage conservent leurs portions géométriques.

## Comparaison des volumes de freinage

Distances cumulées des six tours de chaque circuit (mètres) :

| Circuit | Méthode | Fort V178 | Fort candidat | Moyen V178 | Moyen candidat |
|---|---|---:|---:|---:|---:|
| Canada | Pente OLS | 2 136,4 | 659,2 | 1 833,7 | 2 508,5 |
| Canada | Dérivée + moyenne | 2 136,4 | 1 952,9 | 1 833,7 | 2 756,7 |
| Japon | Pente OLS | 763,0 | 169,4 | 2 851,0 | 2 991,1 |
| Japon | Dérivée + moyenne | 763,0 | 790,6 | 2 851,0 | 3 947,6 |
| Autriche | Pente OLS | 1 223,2 | 396,6 | 1 948,2 | 2 002,4 |
| Autriche | Dérivée + moyenne | 1 223,2 | 1 325,5 | 1 948,2 | 2 742,8 |

## Conclusion

- La pente OLS sur une fenêtre d'une seconde écrase trop les pics de décélération : elle sous-estime le freinage fort de 68 à 78 % sur les trois circuits. **Ce candidat est écarté comme reproduction de V178.**
- La dérivée numérique suivie d'une moyenne centrée restitue mieux le volume de freinage fort, mais le freinage moyen reste trop élevé (écarts de +0,9 à +1,1 km sur Canada/Japon et +0,8 km en Autriche). **Ce candidat n'est pas validé non plus.**
- La séparation fort/moyen ne peut pas être réparée en déplaçant le seuil gelé : il faut comprendre l'association temporelle entre la fenêtre de frein actif, le signal de décélération et l'intervalle physique alloué.
- Les catégories virage ne sont pas recalibrées dans cette expérience.

## Prochaine expérience

Conserver le signal brut car_data, comparer les conventions de dérivée (différence arrière, différence centrée, gradient sur timestamps réels), puis appliquer la fenêtre de validité exactement aux intervalles plutôt qu'à des labels de points. Sortir un journal par tour des fenêtres acceptées/rejetées, du ratio brake actif, de la décélération retenue et de la classe attribuée. Cela permettra de localiser les divergences au lieu d'ajuster globalement les volumes.

## Garde-fous

Aucun changement des coefficients V4, des notes des 18 pilotes du jeu, des secondes pilote, des règles sportives ou de la formule. Aucune caractéristique Qualifications traitée. Les données 2024 restent de simples échantillons d'instrumentation.
