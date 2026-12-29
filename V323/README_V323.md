# V323 — registre canonique des six caractéristiques sur 18 GP

V323 matérialise la décision V322 dans un registre unique de 108 cellules (18 GP × 6 caractéristiques).

- Les 54 cellules couvertes par les 9 circuits V183 utilisent la distance V183 broad comme référence sélectionnée.
- Les distances V183 strict restent dans une colonne distincte de diagnostic.
- Les 54 cellules sans télémétrie restent nulles et portent le statut `TELEMETRY_NOT_AVAILABLE`.
- Les distances candidates géométriques ne sont jamais converties en distances télémétriques.
- Aucun zéro n'est injecté pour masquer une absence de données.

Le calendrier sportif demeure de 18 GP ; la couverture de mesures V183 disponible reste de 9 GP. Les temps pilotes, notes et coefficients V4 ne sont pas recalculés dans V323.

Validation : `python -m unittest V323/test_authoritative_18_gp_six_feature_ledger_v323.py -v`.
