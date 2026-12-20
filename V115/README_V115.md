# V115 — profils géométriques simplifiés des 18 circuits

V115 versionne les longueurs de tour et la répartition géométrique des portions droites, virages rapides, moyens et lents pour les 18 manches du calendrier. Les valeurs sont transcrites du classeur de calibration `Calibration_F1_pilote_neutre_18_circuits_v2_telemetrie.xlsx`, onglet `Sollicitations 18 circuits`.

## Portée
- Les 18 longueurs sont disponibles en mètres et kilomètres.
- Les quatre parts géométriques sont conservées en pourcentage.
- Chaque profil porte le statut `simplified_geometry_only`.
- Les données ne sont ni des chronos de référence, ni des distances de course, ni une validation physique complète.

Cette livraison suit la consigne de poursuivre le moteur avec des profils simplifiés plutôt que de bloquer le développement sur la certification complète des tracés. Les paramètres de course non présents dans les sources ne sont pas inventés.

API : `GET /api/new-game/circuits`.

Tests : `python -m pytest -q V115/test_f1_simplified_circuit_geometry_v115.py`.