# V270 — distinction carburant des essais libres et carburant de course

## Constat
V267 calcule la charge de carburant des séances d'essais libres avec le modèle V40, une distance de référence de 305 km et la marge de deux tours retenue pour cette fonctionnalité. Cette référence permet de tester les choix de charge 10/25/50/100 % en essais libres.

Elle ne constitue pas le carburant initial d'un Grand Prix. Le contrat V117 exige une valeur de course par pilote ; les tours/distances exacts de chaque GP et le calcul correspondant doivent être établis séparément à partir de données approuvées. La capacité de réservoir n'est pas fournie par le modèle V40.

## Modification
- Clarification du champ initial_fuel_kg dans l'inventaire V264.
- Test de régression empêchant de confondre le calcul V267 des essais avec l'entrée carburant de course V117.
- Le champ reste bloquant ; aucune valeur n'est générée et le lancement de saison reste désactivé.

## Conservation
Aucun calcul V267, coefficient, chrono, réglage, stratégie, règle sportive, graine ou résultat antérieur n'est modifié.

## Tests
V264/test_f1_v117_input_manifest_v264.py est inclus dans le workflow V86 de régression globale. Le résultat CI doit être vérifié sur la tête V270 avant validation.
