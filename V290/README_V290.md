# V290 — météo historique réelle des 18 GP

V290 ajoute un fournisseur de météo de course historique fondé sur FastF1.
Il extrait exclusivement la session de course (R) de l'année de référence
déjà conservée dans V272.

- air_temp_c : médiane des relevés AirTemp valides.
- track_temp_c : médiane des relevés TrackTemp appariés.
- sample_count, season_year, session, source_url et aggregation assurent la traçabilité.

Aucune donnée d'essais ou de qualification n'est utilisée. Les valeurs
manquantes, hors plage ou non finies sont écartées. Si aucune paire valide
ne subsiste, l'import échoue explicitement, sans valeur par défaut.

Circuits allemands : Hockenheim utilise le Grand Prix d'Allemagne 2019 ;
Nürburgring utilise le Grand Prix de l'Eifel 2020.

Utilisation : load_race_weather_v290(gp) pour un GP ;
build_race_weather_reference_v290() exige les 18 GP exacts et échoue
si une seule session est indisponible.

Tests : python -m pytest -q V290/test_race_weather_reference_v290.py

La disponibilité réelle des 18 sessions et leur complétude doivent être
confirmées par l'exécution CI. V290 ne débloque pas encore les pertes pit lane.
