# V186 — validation séquentielle des six caractéristiques

Date : 23 décembre 2026  
Branche : `v186-reconstructed-six-feature-engine`  
Commit de départ contrôlé : `653e5226ddb03700198216cb2a08d32d3a062855`

## Règle de séquencement

Une caractéristique est traitée seule. Elle n'est déclarée validée que si :
1. sa définition respecte la référence V178 et les paramètres gelés ;
2. les données sources et leur provenance sont vérifiables ;
3. les résultats sont comparés séparément par circuit et par tour aux volumes de référence ;
4. les tests automatisés passent sans masquer d'erreur ;
5. aucun écart n'est corrigé par déplacement arbitraire d'un seuil ou d'un coefficient.

Ordre obligatoire :
1. performance freinage ;
2. maîtrise freinage ;
3. performance virage rapide ;
4. performance virage lent ;
5. performance accélération ;
6. maîtrise accélération.

La caractéristique Qualifications reste hors périmètre jusqu'à validation des six précédentes.

## Porte 1 — performance freinage

**Statut : NON VALIDÉE — diagnostic existant insuffisant pour reproduire V178.**

Référence conservée :
- seuil fort/moyen : 22,222222 m/s² (gelé) ;
- frein actif : au moins 50 % des échantillons de la fenêtre avec brake > 0 ;
- fenêtre centrée : durée 0,75 à 1,25 s, sans trou interne supérieur à 0,75 s.

Résultats documentés sur six tours par circuit (Canada, Japon, Autriche) :

| Circuit | Méthode | Fort référence (m) | Fort candidat (m) | Moyen référence (m) | Moyen candidat (m) |
|---|---|---:|---:|---:|---:|
| Canada | pente OLS | 2 136,4 | 659,2 | 1 833,7 | 2 508,5 |
| Canada | dérivée + moyenne | 2 136,4 | 1 952,9 | 1 833,7 | 2 756,7 |
| Japon | pente OLS | 763,0 | 169,4 | 2 851,0 | 2 991,1 |
| Japon | dérivée + moyenne | 763,0 | 790,6 | 2 851,0 | 3 947,6 |
| Autriche | pente OLS | 1 223,2 | 396,6 | 1 948,2 | 2 002,4 |
| Autriche | dérivée + moyenne | 1 223,2 | 1 325,5 | 1 948,2 | 2 742,8 |

Interprétation :
- la pente OLS sous-estime fortement le freinage fort ; elle est écartée comme reproduction de référence ;
- dérivée numérique suivie d'une moyenne centrée rapproche le freinage fort, mais surestime le freinage moyen ; elle n'est pas validée ;
- le seuil gelé n'est pas déplacé pour faire correspondre les volumes ;
- l'erreur restante doit être localisée dans la construction temporelle du signal et l'association entre frein actif, décélération et intervalle physique.

### Test suivant requis pour la porte 1

Produire un journal intervalle par intervalle et par tour, comparant uniquement les conventions de dérivée sur timestamps réels (différence arrière, différence centrée, gradient), sans modifier fenêtres, seuils, géométrie, synchronisation ou allocation. Le rapport doit fournir pour chaque intervalle : timestamps, vitesse brute, dérivée candidate, ratio brake actif, validité de fenêtre, classe retenue, distance allouée et motif d'exclusion.

La validation de la performance freinage reste bloquée tant que ces résultats ne reproduisent pas les références séparément pour les trois circuits et les 18 tours témoins disponibles.

## Portée actuelle des preuves

- 18 tours témoins Canada/Japon/Autriche : sources GPS et car_data vérifiées identiques à l'archive source sélectionnée (36/36 flux).
- La projection GPS et la synchronisation sont validées sur ces 18 tours selon le rapport V186 diagnostic 15.
- Le moteur six caractéristiques demeure une reconstruction provisoire ; le script courant utilise une pente OLS candidate et des labels géométriques/zones déjà fournis.
- Le moteur historique exact ayant généré les manifestes V177/V178 n'a pas été retrouvé dans les PR et répertoires historiques audités.
- Le dernier run GitHub Actions `51278408148` est `action_required` et ne fournit aucun job exécutable consultable ; il ne constitue pas un résultat de tests réussi.

## Garde-fous

Aucun changement des coefficients V4, des notes pilotes, des règles sportives ou des mécanismes pneus/trafic gelés. Aucun résultat exploratoire n'est promu en règle. Aucune caractéristique Qualifications n'est commencée.
