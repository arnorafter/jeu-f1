# V109 — pont d'export du moteur vers l'interface

V109 fournit un raccordement réutilisable entre un résultat réel
`SeasonResultV103` et le contrat JSON V104 consommé par l'interface V105.

`export_live_season_v109(season, destination)` :
- accepte uniquement le résultat produit par V103 ;
- réutilise le sérialiseur officiel V104 ;
- refuse les structures incohérentes et les valeurs non JSON ;
- écrit un fichier JSON UTF-8 ;
- publie le fichier de manière atomique pour éviter qu'une interface lise
  un export partiel si une écriture est interrompue.

Cette version ne fabrique pas une saison, ne définit pas de plans de course
inconnus et ne fournit pas encore de serveur web. Le moteur appelant doit lui
transmettre un véritable résultat V103.

Tests : `python -m pytest -q V109/test_f1_season_export_v109.py`.
