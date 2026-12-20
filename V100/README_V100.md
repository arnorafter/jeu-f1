# V100 — composition V99 → V98 → V91

## Statut
Couche additive de composition livrée. V100 relie l'adaptateur d'intervalles d'incident V99 au contrôle explicite V98 et au calendrier physique consommé par V91.

## Contrat
- Les intervalles d'incident sont fournis explicitement par l'appelant.
- Le calendrier V99 est injecté dans une copie immuable de la configuration V91.
- Le plan de transitions V98 est fourni explicitement et doit correspondre exactement au calendrier.
- En cas d'incohérence, l'exécution est refusée avant la simulation.
- Les effets physiques V91 et les événements de contrôle V87/V98 sont conservés dans le résultat.

## Limites
V100 ne détecte pas les incidents en direct et ne déclenche pas la Safety Car en cours de boucle. Les décisions de déploiement, de libération des retardataires et de reprise restent explicites et fournies par l'appelant. Aucun paramètre sportif ou coefficient n'est modifié. Pas de VSC.

## Tests
`test_f1_safety_car_controlled_race_v100.py` vérifie la composition V99→V98→V91, les 18 voitures, le registre physique par tour, et le rejet d'un plan incohérent.

## Étape suivante
Créer dans une nouvelle version additive le point d'injection événementiel de la boucle V91. Ne pas modifier V91 ni ses règles figées.
