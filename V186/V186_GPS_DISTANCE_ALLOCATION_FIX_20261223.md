# V186 — correction de l'allocation par distance GPS

Date : 2026-12-23
Branche : `v186-reconstructed-six-feature-engine`

## Corrections enregistrées

1. `projected_interval_allocation_v186.py` calcule désormais la distance physique de chaque intervalle par `s[i+1] - s[i]`, c'est-à-dire le delta curviligne GPS synchronisé. L'ancienne version utilisait la vitesse car_data moyenne multipliée par la durée, ce qui ne garantissait pas une allocation sur la trajectoire projetée.
2. `telemetry_geometry_pipeline_v186.py` expose explicitement le facteur empirique 0,1 via `OPENF1_GPS_XY_TO_GEOMETRY_SCALE` et `openf1_gps_xy_to_geometry_units`. Ce facteur est propre à l'alignement constaté avec le classeur de géométrie ; l'unité physique d'origine des champs OpenF1 n'est pas affirmée.
3. La synchronisation stricte et la synchronisation avec masque utilisent toutes deux une limite par défaut de 0,75 s. La fonction avec masque invalide les temps hors couverture et les interpolations dont le segment GPS de rattachement dépasse cette limite.
4. Ajout de tests de régression pour le facteur d'échelle, le rejet des trous GPS supérieurs à 0,75 s et la conservation des distances après découpage géométrique.

## Contrôles et limites

- Les fichiers corrigés et le fichier de tests ont été relus après écriture sur la branche.
- Le contrôle GitHub Actions par SHA n'a pas encore retourné de run associé au commit de tests ; aucun succès CI n'est revendiqué dans ce rapport.
- Les tests ne constituent pas encore un rejeu complet des 18 tours.
- Les données GPS synchronisées avec car_data doivent encore être rejouées sur les 18 tours, avec le masque GPS appliqué à chaque fenêtre, puis comparées aux références V177 tour par tour et circuit par circuit.
- L'allocation des portions doit rester exclusive, avec priorité V177 freinage → virage → accélération et conservation de distance.
- Le seuil unique de freinage reste inchangé à 22,222222 m/s².

## Décision

Cette livraison corrige le fondement de la distance d'allocation, mais ne valide pas « performance freinage ». Ne pas passer à « maîtrise freinage » et ne pas modifier les coefficients V4, les notes pilotes, les règles sportives ou les mécanismes pneus/trafic gelés.
