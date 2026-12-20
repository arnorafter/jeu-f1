# V97 — exécution complète d'une saison

V97 raccorde les blocs déjà existants sans modifier leurs règles :
- chaque Grand Prix est exécuté par V93 (potentiel voiture V92 puis simulation physique V91) ;
- V95 transforme le résultat final en classement officiel et points ;
- V96 cumule les points des manches pour les titres pilotes et constructeurs.

## Contrôles de saison
Avant de lancer la première course, V97 vérifie que les noms de GP sont uniques,
que chaque manche comporte 18 voitures aux identifiants uniques et que les 18
associations voiture/pilote/écurie restent identiques sur toute la saison.
Les doublons ou une grille incohérente sont donc rejetés avant toute simulation.

## Résultat
`run_season_v97(rounds)` retourne les classements officiels de chaque GP et les
classements cumulés pilotes/constructeurs. Les départs, points et manches traitées
proviennent des résultats V95/V96. Les égalités et le barème restent ceux des
versions précédentes.

## Limites explicites
Cette orchestration exécute les manches fournies ; elle ne génère pas encore
automatiquement les 18 configurations de calendrier, n'ajoute pas de données de
circuits non fournies et ne rend pas l'interface utilisateur jouable. La physique
de Safety Car reste celle du moteur existant : neutralisation spatiale, compression
physique du peloton et procédure de relance dynamique ne sont pas revendiquées.
Aucune règle sportive, note, pondération ou constante validée n'est modifiée.

## Régression saison complète
Le jeu de tests V97 comprend également une exécution de bout en bout des 18 manches définies par `GP_NAMES` dans V92. Chaque manche utilise un profil de circuit synthétique de validation (5,0 km) afin de tester la chaîne de saison sans prétendre certifier les données détaillées des circuits. Le test vérifie les 18 classements de 18 voitures, les 18 départs par pilote, les 54 départs cumulés par écurie et la cohérence des totaux de points pilotes/constructeurs. Il vérifie aussi que le moteur physique a bien traité 18 × 3 × 18 passages voiture/tour. Les profils synthétiques sont réservés à la régression technique et ne remplacent pas les profils de circuit de jeu.
