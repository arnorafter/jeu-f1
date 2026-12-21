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

## Résultats V146

GitHub Actions [run 50753302367](https://github.com/arnorafter/jeu-f1/actions/runs/50753302367) : **284 tests réussis en 31,06 s**.

Les six tours contiennent 1 809 positions Location originales au total (302, 304, 303, 290, 303 et 307). Le recalage global sur le centerline donne un RMSE de **10,958 m** avec 300 points d'alignement. L'erreur moyenne de projection par tour est comprise entre **5,71 et 5,96 m** ; le maximum par tour est compris entre 24,37 et 30,31 m.

L'utilisation de toutes les positions GPS ne réduit pas significativement le RMSE global par rapport au V144 à 150 points (10,955 m). Elle densifie néanmoins la correspondance temporelle avec car_data et déplace la répartition des expositions entre catégories ; les mesures restent donc à traiter comme des observations de recherche, pas comme des coefficients validés.

Moyennes par tour inchangées au niveau global car elles proviennent des mêmes enregistrements car_data : **8,921 s** de frein actif, **53,897 s** à accélérateur >=95 et **3,870 s** pour le proxy traction. La couverture car_data intégrée après exclusion des interruptions est comprise entre **97,35 % et 98,59 %**.

Ventilation des expositions par catégorie sur les portions physiques :
- Ligne droite : 9,27 % du temps de catégorie avec frein actif ; 86,77 % à accélérateur >=95.
- Virages rapides : 5,79 % frein actif ; 79,88 % à accélérateur >=95.
- Virages moyens : 14,73 % frein actif ; 47,31 % à accélérateur >=95.
- Virages lents : 36,78 % frein actif ; 9,16 % à accélérateur >=95.

Ces pourcentages utilisent uniquement les intervalles car_data intégrés et rattachés à la catégorie par horodatage. Freinage et traction restent des couches superposées ; aucun temps n'est ajouté au chrono.
