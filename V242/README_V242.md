# V242 — résolution des optima par séance

V242 formalise la règle validée : les six paramètres non moteur partagent
exactement la même cible en qualification et en course. Les deux paramètres
moteur disposent chacun de deux cibles distinctes (qualification et course).

## Contrat de données

Pour chaque GP, saison et météo :
- 6 lignes `ALL_SESSIONS` : ailerons, hauteur de caisse, suspension,
  répartition des freins et différentiel ;
- 2 lignes `QUALIFYING` + 2 lignes `RACE` : les deux modes moteur.

Soit 10 lignes par GP et météo. Les états météo admis sont DRY, WET et SOAKED.

## Protection des données approuvées

V242 ne modifie pas les archives V238, V239 ou V240. Il refuse les valeurs
provisoires, doublons, valeurs hors plage et toute cible moteur manquante.
Il n'accepte jamais une cible moteur `ALL_SESSIONS` comme remplacement d'une
cible de séance.

**Important :** les archives V238/V239/V240 actuelles ne contiennent qu'une
cible `ALL_SESSIONS` par paramètre. Les valeurs moteur qualification/course
ne sont donc pas encore disponibles. V242 fournit le contrat et le résolveur,
mais échoue volontairement en production tant que ces quatre cibles moteur
par GP/météo n'ont pas été calibrées et approuvées. Les valeurs synthétiques
des tests servent uniquement à vérifier le routage ; elles ne sont pas des
données du jeu.

## Calcul du malus

La fonction publique `calculate_setup_penalty_v242` résout la cible en
interne puis délègue à V237. Elle ne renvoie ni optimum, ni écart détaillé,
ni indice permettant de retrouver une cible. Le coefficient validé de V237
reste inchangé : 0,00526316 seconde par point et par tour.

## Tests

La suite couvre les 18 GP et les trois états météo avec des fixtures
explicitement synthétiques, l'égalité des six cibles partagées, la distinction
des deux cibles moteur, les refus de repli, les données invalides, l'absence
de fuite des optima et l'intégration V237.
