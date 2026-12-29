# V322 — adoption de V183 comme référence définitive

## Décision de référence
V183 est la méthode de référence pour les six caractéristiques. V177 et V178 restent des archives de comparaison et ne pilotent plus les valeurs retenues.

Pour éviter de mélanger deux définitions concurrentes dans une même série, **V183 broad** est retenue comme série de référence pour les deux caractéristiques d'accélération. La série V183 strict est conservée à titre de diagnostic/sensibilité, sans être additionnée ni mélangée à la série broad.

## Exemple Japon
Les valeurs V178 à zéro pour la sortie de virage ne sont pas reprises. V183 broad fournit :
- Sortie de virage : **3 833,2 m**
- Relance : **4 438,7 m**

Les valeurs V183 strictes restent disponibles séparément dans le JSON source.

## Limite de couverture
Le calendrier sportif reste de 18 GP. Le calcul télémétrique V183 disponible couvre 9 circuits et 54 tours, soit 54 cellules circuit × caractéristique renseignées. Les 9 autres GP restent non couverts par la télémétrie V183 : aucune extrapolation, aucun zéro de remplacement et aucune fausse mesure ne seront créés. Le registre géométrique complet reste distinct des mesures télémétriques.

## Intégrité du jeu
Cette décision ne modifie aucun temps pilote, aucune note, aucun coefficient V4 ni aucune règle de simulation. Les données V177/V178 sont conservées sans écrasement.

Validation : `python -m unittest V322/test_v183_authoritative_baseline_v322.py -v`.
