# Référentiel officiel unique — moteur et châssis

**Statut : FIGÉ — approuvé le 19 décembre 2026.**

Cette transcription correspond au classeur officiel `Notes_figees_moteurs_chassis_F1.xlsx`, qui reste la source de vérité en cas de divergence.

## Périmètre et méthode

Le potentiel statique voiture est exclusivement la somme des contributions moteur et châssis. Référence : **70**. Coefficient moteur : **0,04 s par point** ; coefficient châssis : **0,02 s par point**. Chaque exposition de critère est divisée par sa moyenne sur les 18 GP.

- Moteur : `0,04 × (note − 70) × poids_normalisé`.
- Châssis : `0,02 × (note − 70) × poids_normalisé`.
- Potentiel voiture : somme moteur + châssis.
- Signe positif : temps gagné ; signe négatif : temps perdu.

## Notes moteur officielles

| Motoriste | Puissance | Couple | Efficacité énergétique | Exploitabilité | Total |
|---|---:|---:|---:|---:|---:|
| Ferrari | 75 | 65 | 65 | 75 | 280 |
| Honda | 65 | 65 | 75 | 75 | 280 |
| Mercedes | 75 | 65 | 75 | 65 | 280 |
| Renault | 65 | 75 | 75 | 65 | 280 |

## Notes châssis officielles

| Écurie | Motoriste | Aérodynamique | Équilibre | Virages rapides | Virages lents | Freinage | Traction | Total |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Ferrari | Ferrari | 70 | 70 | 65 | 75 | 65 | 75 | 420 |
| McLaren | Honda | 75 | 65 | 70 | 65 | 70 | 75 | 420 |
| Mercedes | Mercedes | 65 | 75 | 70 | 70 | 65 | 75 | 420 |
| Benetton | Honda | 65 | 75 | 75 | 70 | 65 | 70 | 420 |
| Williams | Renault | 65 | 65 | 75 | 75 | 70 | 70 | 420 |
| Red Bull | Renault | 75 | 70 | 65 | 75 | 70 | 65 | 420 |

## Traction et poids normalisés

La note de traction châssis n'est pas fixée à 70 pour toutes les écuries : les valeurs sont celles du tableau ci-dessus. Le poids « Châssis — Traction » est distinct : il représente la traction effective issue de la télémétrie (proxy), convertie en poids normalisé. Le couple moteur utilise le poids « Moteur — Sollicitation couple / traction ». Les poids complets des dix critères et des 18 GP figurent dans l'onglet « Poids normalisés » du classeur officiel.

## Exclusions

Pilote, réglages, pneus dynamiques, carburant, météo, trafic, stratégie et fiabilité sont exclus du potentiel statique. La fiabilité moteur et la gestion des pneus restent des systèmes distincts.

## Contrôles du classeur

- 18 GP et 6 écuries.
- Chaque motoriste totalise 280 points ; chaque châssis totalise 420 points.
- Trois meilleurs potentiels théoriques par écurie sur les 18 GP.
- Gain moyen saisonnier par écurie : 0 s/tour à l'arrondi numérique près.
- Écart saison moyen P1–P6 : 0,1656586438 s/tour ; maximum : 0,4055425567 s/tour.

Ces contrôles certifient la cohérence arithmétique du modèle, pas des performances physiques réelles ni un résultat garanti en course.

## Gouvernance

Aucune note, pondération ou constante de ce référentiel ne peut être modifiée sans validation explicite de l'utilisateur.
