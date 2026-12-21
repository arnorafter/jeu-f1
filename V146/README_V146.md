# V146 — Australie : GPS à pleine résolution

V146 reprend exactement les six tours de référence V144/V145, mais remplace les 150 points GPS échantillonnés par **tous les enregistrements Location originaux** de l'archive OpenF1.

- 290 à 307 positions Location originales par tour (1 809 positions au total).
- 284 à 295 mesures car_data originales par tour.
- Alignement géométrique recalculé avec 300 points d'alignement.
- Projection de chaque position Location sur le centerline TUMFTM V141 et les portions détaillées V132.
- Rattachement des mesures frein/accélérateur aux portions par horodatage, sur les mêmes tours.
- Les intervalles car_data supérieurs à 0,75 s restent exclus pour ne pas interpoler à travers une interruption.
- Freinage et traction restent des expositions superposées, jamais ajoutées au chrono.

Cette étape mesure si l'utilisation de toutes les positions GPS améliore l'alignement et la localisation des expositions par rapport au sous-échantillonnage V144. Aucun paramètre de production ni aucune règle de jeu ne change.
