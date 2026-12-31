# V331 — comparaison appariée de dix GP en courses complètes

V331 complète le comparatif chronométrique V330 par une comparaison **de 20 courses réellement exécutées par le moteur** : dix courses de référence et dix courses avec le raccordement V318/V316/V319, chacune avec les 18 pilotes.

## Méthode

Pour chaque GP, les deux simulations utilisent exactement le même plan V117 : grille et profils, potentiel voiture V92, distance de course, météo, pneus, arrêts, Safety Car, paramètres physiques et seed. Le seul différentiel est l'application de la couche pilote/circuit V318 + V316 via V319 dans la seconde course.

Les deux classements sont établis par V95 et les deux championnats partiels de dix GP sont agrégés par V96. Le rapport expose les positions, temps écoulés, points et différences par pilote et par GP.

## Contrat d'entrée et limite importante

La fonction exige le payload complet de saison V117 (18 GP et 18 entrées pilote explicites). Elle refuse les données manquantes : aucun carburant, météo, pneu, arrêt ou seed n'est inventé par V331.

Le test automatisé utilise le fixture synthétique V117 uniquement pour vérifier le mécanisme. Ses résultats ne constituent pas une simulation représentative de la saison finale. V114 documente toujours les entrées de course à renseigner avant qu'une simulation de saison réelle puisse être lancée. En l'absence d'un payload de saison réellement configuré, aucun classement « réel » n'est publié.

## Test

```bash
python -m unittest V331.test_full_race_ten_gp_comparison_v331 -v
```
