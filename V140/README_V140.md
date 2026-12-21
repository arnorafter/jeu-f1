# V140 — allocation temporelle pondérée par la distance parcourue

V140 améliore la répartition des temps GPS par portion, sans toucher à la physique de production.

V139 attribuait 50 % du temps d'un intervalle aux deux portions situées aux extrémités lorsqu'un intervalle traversait une frontière. Cette approximation est biaisée lorsque les distances parcourues de part et d'autre sont différentes.

V140 utilise la géométrie du circuit et les positions projetées V138 :
- convertit chaque projection en abscisse curviligne le long du circuit ;
- déroule les positions pour gérer le passage de la ligne départ/arrivée ;
- découpe chaque intervalle GPS sur toutes les portions traversées ;
- répartit le temps au prorata de la distance parcourue dans chaque portion ;
- vérifie la conservation exacte du temps total.

Hypothèses explicites : les échantillons suivent le sens positif du circuit et deux échantillons consécutifs ne couvrent pas plus d'un tour. Les données non conformes sont rejetées.

**Limite :** cette méthode ne remplace pas encore l'étude des tours réels multi-circuits. Elle ne modifie aucun chrono de production, coefficient, réglage ou règle sportive.
