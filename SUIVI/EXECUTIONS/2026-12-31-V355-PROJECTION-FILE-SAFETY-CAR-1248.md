# Exécution F1 — V355 projection file Safety Car — 31 décembre 2026, 12h48 UTC

## Livré
- `V355/safety_car_queue_projection_v355.py` : adaptation additive d'un snapshot V91 de 18 voitures vers le contrôleur V87.
- Validation stricte : 18 voitures, un seul tour source, IDs uniques, progression et temps finis/non négatifs.
- Ordre préservé : progression fractionnaire V91, puis temps écoulé pour départager les égalités.
- Six tests dédiés réussis (6/6) dans GitHub Actions. Le workflow chronométrie gelée déclenché en parallèle est également vert.

## Limites
La file reste logique. Aucun mouvement spatial, aucune vitesse SC, aucun calcul de distance, aucune compression physique et aucun ordre de relance ne sont simulés. Les règles manquantes V354 restent bloquantes. Aucune VSC.

## Préservation
Aucun coefficient, chronométrage, score, règle sportive, modèle de pneus ou résultat historique n'a été modifié.

## Suite
Faire valider et intégrer PR #200, puis étudier les données de progression et de position disponibles pour un modèle de compression uniquement si une source géométrique authentique et des règles approuvées sont présentes.
