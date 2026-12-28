# V290 — météo historique réelle des 18 GP

V290 construit un référentiel météo exclusivement à partir des données de la session Race. Pour les éditions 2023+, la source primaire est l'API publique OpenF1. Les températures sont calculées par médiane des relevés finis air/piste de la course, avec provenance, année, nombre d'échantillons et URL.

Pour les deux références antérieures à 2023, les valeurs viennent des rapports officiels de course :
- Hockenheim 2019 : air 22 °C et piste 28 °C au départ de la course, rapport officiel Pirelli : https://press.pirelli.com/2019-german-grand-prix---race/
- Nürburgring / Eifel 2020 : air 8 °C et piste 17 °C, récapitulatif officiel Haas de la course : https://www.haasf1team.com/news/race-recap-eifel-grand-prix

Aucune donnée d'essais ou de qualification n'est utilisée. Les valeurs absentes, non finies ou hors plage ne sont pas remplacées par une estimation. Le mapping comprend les 18 GP et garde les deux courses allemandes distinctes.

## Collecte réelle du 28 décembre 2026

Le premier essai FastF1 3.10.0 puis 3.8.3 a échoué car les endpoints Live Timing de F1 ne fournissaient pas la météo au runner (échecs d'authentification / réponses indisponibles). La source OpenF1 a ensuite fourni 14 GP réels sur 18 lors du run [52333355927](https://github.com/arnorafter/jeu-f1/actions/runs/52333355927). L'artefact a été téléchargé et contrôlé : les 14 lignes contiennent des observations OpenF1 réelles, avec médianes et nombres d'échantillons ; les échecs restants étaient Canada (filtre de lieu trop strict), Chine (HTTP 429), Hockenheim et Nürburgring (ancien fallback FastF1 inaccessible).

Le correctif courant :
- interroge l'index des sessions Race par année puis normalise les accents et le lieu pour retrouver exactement le GP (notamment Montréal) ;
- réessaie les réponses HTTP 429 avec temporisation bornée ;
- utilise les deux rapports officiels ci-dessus pour Hockenheim 2019 et Nürburgring 2020 ;
- conserve un artefact JSON par GP, succès et erreurs, et fait échouer le job si la couverture n'est pas complète.

Les tests du fournisseur sont unitaires/mokés ; seule la nouvelle exécution réseau peut confirmer les dernières corrections. V264 ne doit être réduit qu'après lecture de l'artefact et intégration des valeurs dans le manifeste et le parcours V118/V119.

Tests : `python -m pytest -q V290/test_race_weather_reference_v290.py`

V290 ne résout pas les 18 pertes de temps pit lane, qui restent distinctes du changement de pneus et font l'objet de V291.
