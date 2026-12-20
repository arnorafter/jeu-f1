# V122 — audit de l'archive OpenF1 et couverture du calendrier

## Objet
V122 lit l'archive brute versionnée par V121, recompte les lignes de chaque endpoint/session, distingue le nom de session de son type, et rapproche les meetings de 2024 des 18 circuits du jeu. Le rapport est produit dans `data/openf1-race-2024-summary.json`.

## Contrat de prudence
- Aucun chrono, coefficient, réglage, relais ou paramètre de course n'est déduit par V122.
- Les sessions Sprint restent séparées des sessions Race.
- Les correspondances de circuits utilisent des alias explicites, une normalisation Unicode et des comparaisons de noms entiers afin d'éviter les faux positifs (par exemple « Spanish » ne doit pas correspondre à « Spa »).
- Les circuits absents du calendrier source restent explicitement absents ; aucune donnée synthétique n'est ajoutée.
- L'archive contient des données de 2024, donc elle ne couvre pas automatiquement les deux circuits allemands du calendrier de jeu.

## Exécution reproductible
```bash
python -m unittest discover -s V122 -p "test_*.py" -v
python V122/f1_openf1_archive_audit_v122.py --archive data/openf1-race-2024.zip --output data/openf1-race-2024-summary.json
```

Le workflow `.github/workflows/v122-openf1-archive-audit.yml` exécute ces commandes sur GitHub Actions et versionne le rapport généré.

## Résultat source vérifié
V121 a collecté 30 sessions de course (24 sessions « Race » et 6 sessions « Sprint »), 240 fichiers endpoint et 663 877 lignes, sans erreur signalée par le collecteur. Le rapport V122 confirme **16 circuits sur 18** présents dans l'archive 2024 ; seuls Hockenheim et Nürburgring sont absents. La vérification GitHub Actions [run 50664108660](https://github.com/arnorafter/jeu-f1/actions/runs/50664108660) a réussi après correction des alias (tests V122 et génération du rapport).
