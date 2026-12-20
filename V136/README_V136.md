# V136 — contrôle multi-circuit de l'alignement GPS / portions

Trois circuits ont été contrôlés avec les tours de qualification secs 2024, les positions OpenF1 et les centerlines TUMFTM :

- **Austin/COTA** : 1 102 points, résidu d'alignement 6,7 m, 0,117 % d'écart longueur GeoJSON ; accepté pour le pilote.
- **Monza** : 1 159 points, résidu 8,55 m, 0,048 % d'écart ; accepté pour le pilote.
- **Abu Dhabi** : 1 110 points, résidu 23,27 m et longueur centreline +5,029 % vs GeoJSON ; rejeté jusqu'à correction du layout.

Les mappings de portions couvrent tous les points sans trou ni chevauchement. Les séquences de portions ne commencent pas à la ligne de départ ; les offsets circulaires sont conservés.

Les vitesses médianes par catégorie diffèrent fortement entre COTA et Monza : lignes droites +20,10 % à Monza, virages rapides +16,99 %, virages lents -8,75 %. Une vitesse globale par catégorie ne suffit donc pas : les profils doivent être calibrés par circuit.

**Statut : audit de recherche uniquement.** Aucun coefficient de production, vitesse V132 ou paramètre de jeu n'est modifié. Deux circuits passent le contrôle d'alignement ; Abu Dhabi est rejeté ; dix circuits bruts restent à aligner.
