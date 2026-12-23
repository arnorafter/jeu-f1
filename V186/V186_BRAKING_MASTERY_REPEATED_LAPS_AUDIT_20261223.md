# V186 — Audit des freinages répétés — 23 décembre 2026

## Exécution vérifiée
- GitHub Actions run : 51328326715.
- Extraction Python : réussie.
- Artefact téléchargeable : 17661496141 (9,05 Mo compressés ; données brutes 303,9 Mo décompressées).
- Étendue : 3 circuits, 20 pilotes par circuit, 60 couples pilote-circuit.
- Tours retenus : 259 ; tours analysables : 259.
- Événements de freinage détectés : 2 149.

## Résultats de répétabilité intra-pilote
Dispersion relative (coefficient de variation) des mesures entre tours d'un même pilote, médiane sur les 60 couples pilote-circuit :
- Nombre d'événements par tour : 6,56 % (Bahreïn 5,00 %, Silverstone 10,08 %, Spa 5,86 %).
- Vitesse médiane au début des événements : 2,98 % (Bahreïn 2,91 %, Silverstone 3,37 %, Spa 2,80 %).
- Durée médiane des événements : 8,68 % (Bahreïn 5,57 %, Silverstone 10,50 %, Spa 9,60 %).

## Interprétation et limites
La répétabilité apparente est encourageante pour la vitesse d'entrée et le nombre d'événements, mais elle ne valide pas une mesure de maîtrise du freinage. Le script détecte les épisodes du canal binaire brake sans associer chaque épisode à un virage identifié et comparable. Il ne corrige pas la charge carburant, les pneus, le trafic, les réglages ni l'évolution de piste. La vitesse OpenF1 est quantifiée. Les médianes globales peuvent masquer des freinages distincts ou des événements manquants.

La métrique de durée varie davantage et reste sensible à l'échantillonnage. Les 60 échantillons pilote-circuit sont des données de 20 pilotes sur trois circuits, pas une validation des 18 pilotes du jeu.

## Décision
- Extraction multi-tours : techniquement réussie.
- Répétabilité descriptive : mesurée.
- Caractéristique n°2 « maîtrise du freinage » : NON VALIDÉE.
- Aucune note pilote 60–100 et aucun coefficient chronométrique ne sont créés.
- Les caractéristiques gelées, les coefficients V4, les notes et le bloc pneus/trafic restent inchangés.

## Suite nécessaire
Pour valider la caractéristique, il faut identifier les mêmes zones de freinage par position sur la piste, comparer les tours du même pilote dans ces zones, puis vérifier la stabilité du classement entre circuits et la séparation d'avec la performance de freinage. L'extraction actuelle constitue une base de données, pas le score final.
