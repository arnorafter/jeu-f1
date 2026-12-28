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


## Résultat vérifié — run V308 #6

Le rapport complet `historical_german_exposures_v308.json` est archivé dans le dépôt. Il conserve 124 empreintes SHA-256 de fichiers sources et la liste des tours sélectionnés.

| Circuit | Tours acceptés | Pilotes instrumentés | Couverture médiane valide | Contrôle V181 |
|---|---:|---:|---:|---|
| Hockenheim 2019 | 38 | 19 | 96,62 % | 38/38 valides |
| Nürburgring 2020 | 40 | 20 | 94,68 % | 40/40 valides |

Aucun tour sélectionné n'a été rejeté par le seuil de distance de 65 %. Les deux séances ont une météo horodatée appariée ; aucun tour humide n'a été retenu. Le contrôle V181 donne au minimum 521 échantillons par flux à Hockenheim et 741 au Nürburgring, avec 100 % de couverture temporelle selon son seuil de 0,75 s.

Les événements AP restent à traiter avec prudence : le détecteur donne 2,0 événements/tour à Hockenheim et 0,0 au Nürburgring. Ces valeurs sont des expositions candidates, pas une validation du détecteur AP ni une conversion en secondes. Les coefficients V2 et le moteur restent inchangés.

Workflow GitHub Actions `52397523183` : récupération, tests et téléversement de l'artefact réussis.
