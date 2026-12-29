# V316 — diagnostic temporel des données brutes GPS / car_data

## Réalisation
V316 ajoute un lecteur de l'archive ZIP V183 et analyse chaque couple `location.csv.gz` / `car_data.csv.gz` du format déjà utilisé par le replay historique.

Mesures par tour :
- nombre d'échantillons et horodatages invalides ;
- horodatages dupliqués et non monotones ;
- durée et plus grand intervalle positif entre échantillons ;
- nombre et proportion des échantillons voiture situés hors de la couverture GPS ;
- durée avant le début et après la fin de la couverture GPS ;
- recouvrement temporel GPS/car_data rapporté à leur union ;
- indicateur de revue si des anomalies sont détectées.

## Exécution
```bash
python -m unittest V316/test_raw_telemetry_coverage_v316.py -v
python V316/raw_telemetry_coverage_v316.py --zip DONNEES_F1_COMPLETES_RESULTATS.zip --out V316/rapport_temporel_brut.json
```

Le rapport est volontairement distinct des résultats V183 : aucun calcul de projection géométrique, aucun volume de freinage/virage/accélération, aucun chrono pilote.

## Limite actuelle des données
L'artefact brut V183 `v180-openf1-qualifying-raw` (run 51145620029) ne figure plus dans les artefacts accessibles de ce run. Le fichier `DONNEES_F1_COMPLETES_RESULTATS.zip` n'a pas été retrouvé dans le dépôt ni dans la bibliothèque consultable. En conséquence, aucun chiffre de télémétrie réelle n'est publié dans V316 à ce stade. Le script est prêt à exécuter dès que l'archive originale est réintroduite.

## Gouvernance
Diagnostic uniquement. Notes pilotes, coefficients V4, règles de jeu et résultats historiques inchangés.
