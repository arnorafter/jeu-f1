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


## Résultat de collecte réelle — 28 décembre 2026

Le workflow [run 52325994524](https://github.com/arnorafter/jeu-f1/actions/runs/52325994524) a bien exécuté le collecteur, mais l'artefact `v290-real-race-weather-collection` prouve **0/18 session météo chargée** : les 18 sessions retournent `DataNotLoadedError: The data you are trying to access has not been loaded yet` après `Session.load`. Il ne s'agit pas d'une collecte réussie. Le statut GitHub success de ce premier workflow signifiait seulement que le script avait produit et téléversé son rapport, pas que les données existaient.

Le problème public FastF1 [issue #978](https://github.com/theOehrly/Fast-F1/issues/978), signalé en octobre 2026 et toujours visible le 28 décembre, rapporte des réponses HTTP 401 de l'archive livetiming.formula1.com et l'absence de couverture du miroir pour de nombreuses saisons. La documentation FastF1 confirme que la météo est issue du flux Live Timing. OpenF1 propose une API météo historique gratuite depuis 2023 seulement : elle peut aider certains GP récents, mais ne couvre pas les références 2019/2020 Hockenheim et Nürburgring. Sources : https://github.com/theOehrly/Fast-F1/issues/978 ; https://openf1.org/ ; https://openf1.org/docs/.

Correctif de qualité CI : le collecteur échoue désormais avec un code de sortie non nul si une seule session est manquante, tout en conservant l'artefact JSON grâce au step `if: always()`. Ainsi un run rouge signalera réellement l'indisponibilité des données, au lieu de confondre production d'un rapport et extraction complète. Les 36 champs météo restent non résolus dans V264 jusqu'à l'obtention de 18 paires de valeurs sourcées et intégrées.

## V290-B — fournisseur OpenF1 et repli historique

Le fournisseur privilégie désormais l'API météo publique OpenF1 pour les éditions de référence 2023 et ultérieures. Il sélectionne explicitement la session Race par année, pays et lieu, puis calcule les médianes à partir des paires `air_temperature` / `track_temperature`. Les observations de toutes les autres sessions (essais et qualifications) sont exclues.

Les références antérieures à 2023 (Hockenheim 2019 et Nürburgring 2020) restent sur FastF1, sans valeur de substitution. La première collecte FastF1 3.10.0 a échoué pour les 18 GP : les logs indiquent des échecs d'authentification aux endpoints F1. Le client a été épinglé à 3.8.3, mais cette version échoue aussi à charger la météo depuis le runner. Les deux GP allemands restent donc non résolus tant qu'une source historique accessible n'est pas trouvée.

Les tests du fournisseur OpenF1 sont mockés pour vérifier les requêtes, le choix Race, les champs appariés et le refus explicite de la couverture antérieure à 2023. Ils ne prouvent pas à eux seuls la disponibilité réseau réelle ; seul l'artefact de collecte peut le faire.


## Collecte OpenF1 réelle — diagnostic du 28 décembre 2026

Le run [52349918564](https://github.com/arnorafter/jeu-f1/actions/runs/52349918564) a collecté **15 sessions sur 18**. Les données réussies sont de vraies observations OpenF1 de la session Race, agrégées par médiane et tracées par année et nombre d'échantillons. Les trois échecs étaient : Canada (404 sur la recherche de session avec le lieu « Montreal »), Hockenheim (FastF1 DataNotLoadedError) et Nürburgring (FastF1 DataNotLoadedError).

Correction appliquée : le lieu canadien est maintenant « Montréal », conformément à l'usage officiel du nom du site. Le test V290 vérifie ce mapping. La collecte est relancée par les changements V290 ; la nouvelle couverture ne sera annoncée qu'après examen de l'artefact.

Les deux références allemandes restent non résolues : OpenF1 ne couvre que les saisons 2023 et ultérieures, tandis que le repli FastF1 n'a pas chargé les données 2019/2020 dans le run observé. Aucune température ne sera inventée pour compléter les 18 GP.


## Résultat après correction et limitation de débit — 31 décembre 2026

- Run [52960442646](https://github.com/arnorafter/jeu-f1/actions/runs/52960442646) : les tests V290 passent ; collecte réelle terminée et artefact publié [18326833925](https://github.com/arnorafter/jeu-f1/actions/runs/52960442646/artifacts/18326833925).
- **16/18 GP collectés**. Le correctif « Montréal » a rétabli le Canada (2026 : air 12,8 °C, piste 17,9 °C, 160 échantillons). La limitation de débit a aussi permis de collecter la Chine après le 429 observé au run précédent.
- Les deux seuls échecs restants sont Hockenheim 2019 et Nürburgring 2020, tous deux DataNotLoadedError sur le repli FastF1. Aucune valeur n'a été substituée.
- Le workflow reste rouge volontairement puisque la complétude 18/18 n'est pas atteinte ; l'artefact est conservé. La collecte réelle n'est pas déclarée complète.
