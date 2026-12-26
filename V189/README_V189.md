# V189 — inventaire des dépassements observés en course

V189 interroge les sessions Race historiques, puis collecte les événements OpenF1 `overtakes`, les arrêts aux stands et les messages Race Control pour les 18 cibles du jeu.

## Gouvernance des preuves
OpenF1 précise que son flux de dépassements peut inclure les changements dus aux arrêts aux stands et aux pénalités après course, et qu'il peut être incomplet. Chaque événement reste donc `UNCLASSIFIED_REQUIRES_TELEMETRY_AND_CONTEXT`. Les données pit et Race Control sont conservées comme contexte. Aucun événement n'est automatiquement qualifié de dépassement sur piste ; aucun GPS, vitesse, trajectoire ou temps n'est inventé. Ce lot ne peut pas promouvoir les fenêtres V92 au statut `EMPIRICALLY_VALIDATED`.

## Exécution
```bash
python -m pip install requests pytest
PYTHONPATH=. pytest -q V189/test_collect_race_overtake_evidence_v189.py
python -m V189.collect_race_overtake_evidence_v189 --year 2024
```
Le collecteur applique un intervalle de 2,1 s entre requêtes, sans service payant. Les circuits absents sont marqués `NO_RACE_SESSION_IN_SOURCE`, sans remplacement par un autre tracé.

## Étape suivante
Recouper les candidats avec positions et télémétrie GPS/car_data synchronisées, distinguer les échanges en piste des changements aux stands/pénalités, puis seulement envisager une validation empirique des fenêtres.
