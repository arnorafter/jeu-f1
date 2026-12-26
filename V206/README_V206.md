# V206 — affectation du carburant par voiture et par tour

## Problème ciblé
V168 associait chaque frame horodatée à un seul numéro de tour partagé par les 18 voitures. Or, dans une course en temps continu, les voitures peuvent franchir la ligne de départ/arrivée à des instants différents. Un numéro de tour global peut donc sélectionner le mauvais enregistrement de carburant dans le ledger V86.

## Correction additive
V206 introduit `lap_by_car` dans chaque frame : timestamp commun, 18 identifiants, un tour distinct par voiture et les commandes explicites de chaque voiture. La masse de carburant est lue depuis la ligne exacte `(car_id, lap)` du ledger V86. Les tours restent monotones, compris dans la course et présents dans le ledger.

## Préservation
- V168 et ses signatures ne sont pas modifiés.
- Les équations de force V168 sont conservées.
- Masse sèche, limites de force, commandes et coefficients restent des entrées explicites externes.
- Aucune conversion depuis l'usure pneu, la santé moteur, un delta de temps au tour ou un indice de demande.
- Aucun règlement, coefficient gelé, pondération, note pilote ou calendrier modifié.
- Aucun dépassement ni résultat sportif n'est calculé par V206.

## Tests
`PYTHONPATH=runtime:V86:V168:V206 pytest -q V206/test_f1_v86_per_car_lap_force_balance_v206.py V168/test_f1_v86_force_balance_v168.py`

Six tests V206 couvrent les tours différents au sein d'une même frame, l'équation de force, les affectations manquantes, les retours de tour, les tours invalides et les horloges/commandes incomplètes.
