# V283 — précision du test de consommation carburant

## Objet
Corriger une assertion trop stricte dans le test d'intégration V275 qui compare la consommation calculée au différentiel mesuré dans le registre physique de course.

## Diagnostic
La CI V86 run 52073796044 échouait uniquement sur `V275/test_race_fuel_season_integration_v275.py::test_live_race_consumption_uses_the_same_per_lap_engine_modes` :
- consommation du registre : 1.508433 kg ;
- consommation théorique : 1.508433465 kg ;
- écart : 0.000000465 kg.

L'écart est inférieur à un demi-microkilogramme et correspond à la précision de restitution du registre. Le test exigeait huit décimales, ce qui dépassait la précision observable.

## Correctif
L'assertion de test compare désormais à six décimales. Aucune formule de consommation, donnée physique, règle sportive, valeur de carburant ou résultat de simulation n'est modifié.

## Validation
- Commit : `46459891e88ed009a1906825e0bd057162e7e213`.
- GitHub Actions V86 run [52110260277](https://github.com/arnorafter/jeu-f1/actions/runs/52110260277) : queued au moment de la publication.
- Le correctif ne sera déclaré validé qu'après réussite de cette exécution.
