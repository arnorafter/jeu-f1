# V207 — contrat d'enregistrement du départ, sans seuil inventé

## Ce qui est établi
La continuité du projet confirme qualitativement cinq feux, une extinction après délai variable, la réaction du joueur, un faux départ en cas d'anticipation et un envol dégradé en cas de retard. Le classeur de suivi V69 ne fournit pas les valeurs numériques nécessaires.

## Livraison V207
V207 enregistre les cinq horodatages d'allumage, l'horodatage réel d'extinction, l'état déclaré du tour de formation et les horodatages de mouvement des 18 voitures. Il calcule le délai effectivement observé entre le cinquième feu et l'extinction, puis le décalage de chaque mouvement par rapport à l'extinction.

Seul un mouvement strictement antérieur à l'extinction est marqué comme anticipation. Une réaction positive est enregistrée, mais n'est pas classée « bonne » ou « tardive ». Un échantillon manquant reste manquant.

## Ce qui reste volontairement absent
- Aucun délai minimal/maximal d'extinction.
- Aucun seuil de réaction ou d'envol tardif.
- Aucun coefficient de départ, bonus, pénalité ou probabilité d'incident.
- Aucune simulation du tour de formation ni décision sur sa procédure.
- Aucun classement ou chronométrage de course modifié.

Les événements doivent venir d'horodatages explicites ; les fixtures des tests sont synthétiques et ne sont pas une calibration F1.

## Tests
`PYTHONPATH=V187:V207 python -m pytest -q V207/test_f1_start_event_recorder_v207.py`
