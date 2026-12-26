# V207 — contrat strict des entrées de grille

## Portée
V207 durcit uniquement la frontière d'entrée de V187 : 18 identifiants de voitures non vides, textuels, sans espaces parasites, uniques et identiques entre roster attendu et ordre de qualification. Les positions des slots doivent être des entiers stricts (un booléen Python n'est pas accepté comme position).

## Préservation
- L'ordre de qualification est conservé exactement ; aucun reclassement n'est effectué.
- V187 reste inchangé.
- Aucun tour de formation, séquence de feux, délai, réaction, envol, faux départ, pénalité ou aléa n'est inventé.
- Aucun paramètre sportif, coefficient, pondération, profil pilote ou calendrier modifié.
- V207 est un contrôle d'entrée, pas une livraison de la mécanique de départ.

## Tests
`PYTHONPATH=V187:V207 python -m pytest -q V207/test_f1_starting_grid_input_contract_v207.py V187/test_f1_starting_grid_v187.py`

## Validation finale
Le contrat rejette également les objets slot qui ne sont pas des instances de `StartingGridSlotV187`. La CI exécute les tests V207 et la suite de compatibilité V187.
