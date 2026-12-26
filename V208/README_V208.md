# V208 — validation stricte des horodatages du départ

## Défaut traité
V207 convertissait ses valeurs avec `float(...)`. Cette conversion accepte aussi des booléens et des chaînes numériques, ce qui peut transformer une donnée mal typée en horodatage apparemment valide.

## Correction additive
V208 ajoute un adaptateur strict avant l'enregistreur V207 :
- timestamps numériques réels uniquement (booléens et textes refusés) ;
- valeurs finies uniquement (NaN et infinis refusés) ;
- exactement cinq timestamps de feux ;
- mouvements fournis dans une correspondance voiture → timestamp, avec `None` conservé comme mesure absente ;
- les valeurs validées sont ensuite transmises au moteur V207 sans changer ses règles d'interprétation.

## Préservation
Aucun délai minimal/maximal, seuil de réaction, seuil d'envol tardif, bonus, pénalité ou probabilité d'incident n'est ajouté. V207 et V187 restent inchangés. Aucun paramètre sportif modifié.

## Tests
`PYTHONPATH=V187:V207:V208 python -m pytest -q V208/test_f1_start_event_recorder_strict_v208.py V207/test_f1_start_event_recorder_v207.py V187/test_f1_starting_grid_v187.py`
