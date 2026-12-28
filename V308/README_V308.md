# V308 — récupération télémétrique historique Hockenheim / Nürburgring

## Sources retrouvées
- Hockenheim 2019, séance de qualification : `TracingInsights/2019`, commit `71871ce0e4c1d24489a328a568f11ce3b8d386bb`.
- Nürburgring 2020, séance de qualification : `TracingInsights/2020`, commit `3b0db1211fbd7dbadc87a8c680a2ac070a02224a`.

Les dépôts publics sous licence MIT (TracingInsights-Archive, 2023) fournissent des données par pilote et par tour : temps, vitesse, régime, accélérateur, frein, coordonnées X/Y et météo horodatée. Les deux sources ont été vérifiées sur les métadonnées de séance et le nom du circuit. Les coordonnées sont conservées en décimètres ; la longueur du chemin X/Y divisée par dix est contrôlée contre le canal Distance avec une tolérance de 30 % destinée à valider l’échelle des coordonnées, pas à certifier une mesure de longueur millimétrique.

## Méthode
- Deux tours secs les plus rapides, avec les trois secteurs disponibles et hors tour de sortie, par pilote.
- Définitions des six catégories, seuils de vitesse/accélération/courbure, fermeture des petits trous, exclusivité des masques, calcul de distance et comptage des événements repris de V174.
- Particularité de source : la télémétrie FastF1 fusionnée a une cadence plus dense que les flux OpenF1 utilisés par V174. Le filtre d'intervalle échantillon utilise donc une borne basse de 0,05 s au lieu de 0,15 s ; borne haute 0,40 s inchangée. Aucun nouvel échantillon n'est interpolé par V308.
- Contrôle qualité V181 conservé : au moins 200 échantillons par flux et au moins 94 % de la durée couverte par des intervalles inférieurs ou égaux à 0,75 s.
- Agrégation identique : moyenne des tours par pilote instrument, puis médiane entre pilotes.

Cette adaptation de cadence est propre à V308 et reste un diagnostic de recherche. Elle ne modifie pas les règles sportives, les coefficients V2, les notes des 18 pilotes du jeu ou le moteur de course. Les pilotes de télémétrie restent uniquement des instruments de mesure ; aucun rapprochement avec le roster du jeu n'est effectué.

## Exécution

```bash
python V308/recover_german_telemetry_v308.py --output V308/historical_german_exposures_v308.json
python -m pytest -q V308/test_german_telemetry_recovery_v308.py
```

Le JSON de sortie conserve les commits sources, les empreintes SHA-256 de chaque fichier consommé, les tours retenus, les exclusions météo et les résultats des contrôles qualité. Hockenheim et Nürburgring ne seront considérés comme couverts qu'après exécution réussie et validation de ce rapport. Aucun chrono pilote ou coefficient de production n'est calculé.
