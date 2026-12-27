# V280 — raccordement du carburant au lancement réel de saison

V280 est le point d'entrée de lancement utilisé par l'application. Il construit les plans V117 (ou V257 si l'IA rivale est activée), applique la règle simple V279 à tous les pilotes et à tous les Grands Prix, puis exécute et publie la saison avec V110.

Aucune réserve ou quantité de carburant n'est demandée au joueur. Les modes moteur de la course restent gérés par la simulation, mais le carburant de départ est calculé dans le pire cas validé (Performance pleine puissance) avec deux tours de marge.

Le fichier V119 historique reste inchangé.
