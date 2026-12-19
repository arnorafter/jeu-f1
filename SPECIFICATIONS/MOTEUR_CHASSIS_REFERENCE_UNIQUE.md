# Référentiel officiel unique — moteur et châssis

**Statut : FIGÉ — approuvé le 19 décembre 2026.**  
Ce document remplace toutes les anciennes règles, notes et calibrations de performance moteur/châssis. Aucun ancien profil ni ancien coefficient ne doit être utilisé.

## Périmètre

Le potentiel chronométrique statique d'une voiture est calculé exclusivement par :

**Potentiel voiture = contribution moteur + contribution châssis.**

Aucun pilote, réglage, carburant, pneu dynamique, météo, trafic ou stratégie n'entre dans cette calibration statique.

## Référence et coefficients

- Point neutre : **70**.
- Moteur : **0,04 seconde par point** d'écart à 70, à sollicitation normalisée.
- Châssis : **0,02 seconde par point** d'écart à 70, à sollicitation normalisée.
- Chaque exposition de critère est divisée par sa moyenne sur les 18 GP.
- Contribution d'un critère moteur : `0,04 × (note − 70) × poids_normalisé`.
- Contribution d'un critère châssis : `0,02 × (note − 70) × poids_normalisé`.
- La somme des contributions moteur et châssis donne le gain/perte voiture du GP.
- Signe positif = temps gagné ; signe négatif = temps perdu.

## Notes moteur officielles

| Motoriste | Puissance | Couple | Efficacité énergétique | Exploitabilité | Total |
|---|---:|---:|---:|---:|---:|
| Ferrari | 75 | 71 | 67 | 67 | 280 |
| Honda | 73,5 | 77,5 | 57,5 | 71,5 | 280 |
| Mercedes | 77,5 | 63,5 | 75,5 | 63,5 | 280 |
| Renault | 69,5 | 79,5 | 65,5 | 65,5 | 280 |

## Notes châssis officielles

| Écurie | Motoriste | Aérodynamique | Équilibre | Virages rapides | Virages lents | Freinage | Traction | Total |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Ferrari | Ferrari | 72,4 | 70,4 | 66,4 | 68,4 | 72,4 | 70 | 420 |
| McLaren | Honda | 75,2 | 71,2 | 71,2 | 63,2 | 69,2 | 70 | 420 |
| Mercedes | Mercedes | 71,2 | 77,2 | 67,2 | 69,2 | 65,2 | 70 | 420 |
| Benetton | Honda | 77,2 | 67,2 | 63,2 | 69,2 | 73,2 | 70 | 420 |
| Williams | Renault | 74,8 | 66,8 | 76,8 | 60,8 | 70,8 | 70 | 420 |
| Red Bull | Renault | 82,4 | 70,4 | 78,4 | 60,4 | 58,4 | 70 | 420 |

## Exclusions

- Fiabilité moteur : exclue du gain chronométrique statique.
- Gestion des pneus : exclue des notes châssis.
- Traction : note neutre fixée à 70 pour toutes les écuries dans ce référentiel.
- Les règles indépendantes de fiabilité/usure des composants moteur, des modes moteur, de consommation et de stratégie de course restent des systèmes distincts ; elles ne modifient pas les notes de performance statique ci-dessus.

## Contrôles d'équilibre

- 4 motoristes × 280 points chacun.
- 6 châssis × 420 points chacun.
- 18 GP évalués.
- 3 meilleurs potentiels théoriques par écurie sur les 18 GP dans le test de référence.
- Écart moyen meilleur–sixième : environ 0,166 s/tour ; maximum observé : environ 0,406 s/tour.

Ces chiffres certifient le calcul interne et l'équilibre obtenu dans le modèle, pas une mesure physique réelle ni le résultat garanti d'une course.

## Règle de gouvernance

Ce fichier est l'unique source de vérité pour les notes et coefficients de performance statique moteur/châssis. Ne pas réintroduire les anciens profils, les anciennes notes à 80, les coefficients de compatibilité historiques, ni les calibrations expérimentales. Toute modification future exige une validation explicite de l'utilisateur.
