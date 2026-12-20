# V99 — préparation explicite du calendrier Safety Car

## Statut
Livraison additive d'un adaptateur déterministe entre des intervalles d'incident explicitement fournis et le champ `RaceConfigV91.safety_car_laps`.

## Contrat
- Les intervalles sont inclusifs et doivent être fournis par l'appelant.
- Les intervalles qui se chevauchent ou se touchent sont fusionnés.
- Les identifiants d'incident sont conservés dans l'ordre d'entrée et doivent être uniques.
- Une liste vide produit un calendrier vide et conserve le comportement sans Safety Car.
- Les tours produits sont destinés à l'entrée existante de V91.

## Limites
Cette version ne détecte pas les incidents, ne déclenche pas d'événement en direct dans la boucle physique V91 et ne remplace pas V87/V98. Elle ne constitue pas une Safety Car dynamique. Elle ne crée aucune règle sportive, aucun VSC et aucun coefficient.

## Tests
`python -m pytest -q V99/test_f1_safety_car_schedule_v99.py`
