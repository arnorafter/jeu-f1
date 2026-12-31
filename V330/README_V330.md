# V330 — raccordement pilote, comparaison 10 GP et interface live

## Étape 1 — raccordement complet

Le pont V319 est appelé systématiquement dans les deux orchestrateurs :
- V103, avant la course V102 de chaque GP de saison, après la préparation voiture V92 ;
- V261, avant la simulation interactive V101, après V92 et avant la grille de départ V187.

Le delta chronométrique V318 est appliqué une fois à `base_lap_time_s`. L'affinité V316 est convertie de sa convention de delta de temps à sa convention de gain puis transmise à V91 via `circuit_affinity_delta_s_per_lap`. Le moteur conserve la répartition validée en trois tiers égaux. Le chemin V314 n'est plus l'option live de production.

Les profils, coefficients, 324 associations, règles de pneus, météo, Safety Car, points et qualifications Q1/Q2 ne sont pas modifiés.

## Étape 2 — comparaison déterministe sur 10 GP

Le module `driver_ten_gp_comparison_v330.py` produit 180 lignes (18 pilotes × 10 GP) et sépare le delta V318 du delta d'affinité V316. Le rapport est dans [COMPARAISON_CHRONOMETRIQUE_10_GP_V330.md](COMPARAISON_CHRONOMETRIQUE_10_GP_V330.md).

Ce résultat est une comparaison chronométrique par tour, pas une classification de dix courses complètes. Les temps cumulés additionnent un delta de référence par circuit et ne représentent pas des temps de course.

## Étape 3 — interaction pilote/circuit

Les 324 associations V316 restent la source de vérité. Les tests existants vérifient les 18 circuits par pilote, les cinq niveaux de barème et la distribution de trois associations par niveau extrême et six neutres. Le pont V319 transmet le gain au moteur V91 sans double application.

## Étape 4 — fiabilisation

La suite V86 couvre V103, V261, V318, V319 et le comparatif V330. V103 comprend déjà une simulation de saison complète sur les 18 GP ; V261 couvre la course interactive de 18 voitures et les commandes joueur. Les résultats GitHub Actions sont le critère de validation de cette livraison.

## Étape 5 — expérience de jeu

L'écran de Grand Prix en direct affiche désormais, pour le pilote sélectionné, le delta V318, le gain d'affinité V316 et le delta net par tour. Le signe est explicité : delta négatif = temps gagné.

## Tests ciblés

```bash
python -m unittest V318.test_driver_chronometry_frozen_v318 V319.test_frozen_driver_grid_bridge_v319 V330.test_driver_ten_gp_comparison_v330 V103.test_f1_safety_car_season_v103 V261.test_live_race_session_v261 -v
```
