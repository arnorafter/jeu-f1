# V280 — raccordement du carburant au lancement réel de saison

V280 est le point d'entrée de lancement utilisé par l'application. Il construit les plans V117 (ou V257 si l'IA rivale est activée), applique la règle simple V279 à tous les pilotes et à tous les Grands Prix, puis exécute et publie la saison avec V110.

Aucune réserve ou quantité de carburant n'est demandée au joueur. Les modes moteur de la course restent gérés par la simulation, mais le carburant de départ est calculé dans le pire cas validé (Performance pleine puissance) avec deux tours de marge.

Le fichier V119 historique reste inchangé.


## Carburant différé V117 → V279

Le lanceur prépare une copie du payload. Le champ initial_fuel_kg reçoit uniquement en mémoire la valeur minimale requise pour construire les objets V117 ; cette valeur est remplacée sur les 18 GP par le calcul V279, basé sur le mode moteur maximal et deux tours de réserve, avant tout appel au moteur de simulation. Le payload utilisateur n'est pas muté. Un garde-fou refuse l'exécution si une voiture conserve la valeur provisoire. Le joueur n'a donc plus à saisir une charge initiale de carburant.
