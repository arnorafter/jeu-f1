# V124 — extraction des fenêtres Safety Car historiques

## Résultat de la source 2024

- Le workflow lit les sessions principales `session_name == "Race"` de l'archive V121.
- La distance est dérivée du dernier tour observé dans `laps.json`, jamais devinée depuis le calendrier.
- Les messages physiques explicites `SAFETY CAR DEPLOYED` et `SAFETY CAR IN THIS LAP` sont appariés par numéro de tour.
- Les messages VSC sont exclus. Un déploiement sans message de rentrée explicite ne crée aucune fenêtre.
- Résultat généré : 18 GP du calendrier de jeu examinés, 16 sessions 2024 correspondantes, 7 fenêtres SC explicites sur 5 GP. Les fenêtres sont conservées comme faits de course et peuvent être converties en `SafetyCarIntervalV99`.

## Raccordement et limites

V124 produit des intervalles factuels compatibles avec l'entrée V99. Il ne choisit pas la décision de libération des retardataires, ne crée pas de probabilité de Safety Car et ne modifie aucun coefficient ou règle validée. Les intervalles peuvent alimenter la préparation du plan V98/V102 ; le raccordement automatique à l'orchestration d'un GP reste le prochain chantier.

Le propriétaire du projet a précisé que l'inventaire historique complet comprend également deux références de saisons antérieures et deux références Monaco. L'archive V121/V124 actuellement traitée est uniquement la source 2024 ; ces autres sources doivent être identifiées et ajoutées au manifeste avant de prétendre à une couverture historique complète. Le décompte « 16/18 disponibles » ne doit donc pas être utilisé comme bilan exhaustif des archives du projet.

## Tests reproductibles

```bash
PYTHONPATH=V99 python -m unittest discover -s V124 -p "test_*.py" -v
PYTHONPATH=V99 python V124/f1_safety_car_reference_v124.py --archive data/openf1-race-2024.zip --output data/openf1-safety-car-reference-v124.json
```

Workflow : `.github/workflows/v124-safety-car-reference.yml`.
