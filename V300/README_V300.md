# V300 — banc de sensibilité isolé de l'intensité de pluie

## Objectif
Mesurer, avec le moteur physique existant V40 et le pont live V299, les effets de plusieurs intensités **fournies explicitement** sur un même scénario météo V292. Le banc produit des agrégats séparés pour les tours pluvieux, les tours secs et la course complète.

## Statut et limites
- Statut obligatoire : `EXPLORATORY_NOT_APPROVED`.
- Les intensités de scénario sont des entrées d'expérience, pas des valeurs par défaut ni une calibration validée.
- Aucun passage de `track_wetness` vers `rain_intensity`.
- Aucun composé intermédiaire/pluie, aucune modification V40/V41, aucun paramètre de production ni réglage de V261 modifié.
- Le banc exige les 18 voitures et vérifie la couverture du journal physique sur chaque scénario.

## Mesures exposées
Usure moyenne par tour, consommation de carburant, delta physique pneus, temps moyen au tour, gomme restante, carburant restant, temps final moyen, couverture du journal et nombre d'arrêts. Les valeurs sont ventilées entre tours RAIN et NONE.

## Exécution
`python -m pytest -q V300/test_rain_sensitivity_v300.py`

Le test utilise trois valeurs de scénario (0,25 / 0,50 / 0,75) uniquement pour démontrer la reproductibilité du banc. Elles ne constituent ni une recommandation ni une proposition de calibration de production.


## Rapport de scénarios reproductible

Le script `python -m V300.run_rain_sensitivity_demo_v300 --output <fichier.json>` exécute la grille contrôlée utilisée par la CI et écrit un rapport JSON complet. Le workflow ciblé publie ce rapport comme artefact GitHub Actions `v300-rain-sensitivity-report`. Les valeurs restent étiquetées exploratoires et non approuvées.
