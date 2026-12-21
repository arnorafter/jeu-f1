# Réglages et essais libres — référence validée

**Statut : VALIDÉ DÉFINITIVEMENT**  
**Périmètre :** règles de découverte des réglages et calcul du malus chronométrique.  
**Date de validation :** 21 décembre 2026.

Cette spécification fige la correspondance des programmes d'essais, le resserrement des plages d'information et la formule linéaire de pénalité. Elle devient la référence de conception pour ce système.

## 1. Les huit paramètres de réglage

1. Aileron avant
2. Aileron arrière
3. Hauteur de caisse
4. Moteur — mode course
5. Moteur — mode qualification
6. Suspension
7. Répartition des freins
8. Différentiel

Les valeurs optimales restent cachées au joueur. Il existe une cible optimale distincte pour la qualification et pour la course. Le joueur choisit lui-même les réglages ; le jeu calcule ensuite le malus par rapport à la cible applicable.

## 2. Les quatre programmes d'essais libres

Chaque programme renseigne exactement trois paramètres. Les recoupements ci-dessous sont volontaires et permettent à un paramètre d'être travaillé par plusieurs programmes.

| Programme | Paramètre 1 | Paramètre 2 | Paramètre 3 |
|---|---|---|---|
| Aérodynamique | Aileron avant | Aileron arrière | Hauteur de caisse |
| Grip mécanique | Hauteur de caisse | Suspension | Différentiel |
| Freinage | Répartition des freins | Suspension | Hauteur de caisse |
| Vitesse et traction | Moteur — mode course | Moteur — mode qualification | Différentiel |

## 3. Déroulement des essais libres

- Le week-end comporte **trois séances d'essais libres**.
- Le joueur choisit un programme pour chaque séance.
- Chaque séance apporte de l'information sur les trois paramètres associés au programme choisi.
- À la fin des trois séances, les coéquipiers apportent une information complémentaire sur **deux paramètres qui n'ont pas été testés** pendant les séances.

### Resserrement des plages d'information

La largeur de la plage d'information ingénieur évolue selon le nombre de fois où un paramètre a été testé :

| Nombre de tests du paramètre | Plage d'information |
|---:|---:|
| 0 | 70 points |
| 1 | 30 points |
| 2 | 13 points |
| 3 ou plus | 5 points |

Les deux informations des coéquipiers donnent une plage de **30 points** aux deux paramètres concernés qui n'ont reçu aucun test en séance.

La plage est une information d'incertitude : elle ne révèle ni la valeur optimale exacte, ni le sens dans lequel le joueur doit corriger son réglage. L'optimum reste caché à l'intérieur de cette plage et n'est pas nécessairement situé en son milieu.

## 4. Formule linéaire du malus chronométrique

La formule retenue est linéaire, identique pour les huit paramètres :

\[
P(d)=0{,}00526316\times d
\]

avec :
- \(d\) : écart absolu, en points de réglage, entre la valeur choisie par le joueur et la valeur optimale cachée applicable ;
- \(P(d)\) : malus en secondes par tour imputable à ce paramètre.

Le malus total est la somme des malus des huit paramètres :

\[
P_{total}=0{,}00526316\times\sum_{i=1}^{8}|R_i-O_i|
\]

où \(R_i\) est le réglage choisi et \(O_i\) l'optimum correspondant (course ou qualification selon la session évaluée).

Repères de malus pour un paramètre :

| Écart au réglage optimal | Malus par tour |
|---:|---:|
| 5 points | 0,0263 s |
| 13 points | 0,0684 s |
| 30 points | 0,1579 s |
| 70 points | 0,3684 s |

## 5. Calibrage et limites d'interprétation

Le coefficient linéaire a été calibré sur le scénario défavorable simulé où la somme des écarts aux optima atteint 285 points :

\[
285\times0{,}00526316\approx1{,}50\text{ s/tour}
\]

Le niveau d'environ **1,5 seconde par tour** correspond donc au scénario de calibration étudié ; ce n'est pas un plafond mathématique universel si les écarts cumulés dépassent 285 points.

La formule est retenue parce que chaque point d'écart produit le même coût chronométrique. Aucun effet quadratique ou bonus correctif caché n'est appliqué.

## 6. Statut des décisions

Les éléments suivants sont désormais **validés définitivement** :
- les quatre programmes et leurs trois paramètres respectifs ;
- les trois séances d'essais libres ;
- le resserrement des plages 70 → 30 → 13 → 5 selon le nombre de tests ;
- les deux informations complémentaires des coéquipiers sur deux paramètres non testés, à une plage de 30 points ;
- le maintien des optima cachés, distincts entre qualification et course ;
- la formule linéaire de malus et son coefficient 0,00526316 seconde par point et par tour.

Toute modification ultérieure de ces règles nécessite une demande explicite de l'utilisateur. Cette validation ne signifie pas que le système est déjà raccordé au moteur de course : elle fige la spécification à implémenter et à tester.
