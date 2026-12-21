# V143 — premier calcul réel des temps par portions

V143 exécute la chaîne GPS → centerline → portions V132 → temps par portion sur trois circuits réels : Australie, Austin/COTA et Monza.

- 6 tours secs par circuit, 18 au total, issus des archives OpenF1 2024 fournies.
- 75 positions GPS interpolées dans chaque tour officiel ; coordonnées OpenF1 converties des décimètres en mètres.
- Alignement géométrique calculé sur le premier tour de chaque circuit, puis réutilisé pour les cinq autres tours.
- Projection des positions sur le centerline TUMFTM versionné V141.
- Allocation du temps sur les 1 350 portions V132, pondérée par la distance parcourue dans chaque portion.
- Les temps sont remis à l'échelle de la durée officielle du tour afin de réconcilier exactement les secondes.

C'est une première mesure empirique, pas une calibration de production : 75 échantillons par tour donnent une ventilation à contrôler. Les vitesses V132, l'ancre meilleur tour 2024 −1 s, les coefficients moteur/châssis et les règles de jeu restent inchangés.
