# V326 — registre unifié des 18 circuits

V326 consolide le registre V324 avec la récupération réelle OpenF1 V325 et les distances V183 broad déjà validées.

## Résultat
- 18 circuits enregistrés, 108 cellules possibles (18 × 6 caractéristiques).
- 9 circuits avec distances V183 broad validées, soit 54 cellules mesurées.
- 4 circuits avec données télémétriques auxiliaires brutes (Abu Dhabi, Imola, Zandvoort, Monza). Les trois premiers disposent aussi d'une collecte OpenF1 2024 récupérée ; Monza reste couvert par la source brute auxiliaire V62.
- 3 circuits avec agrégats seulement (Bahreïn, Silverstone, Spa).
- 2 circuits géométrie seulement (Hockenheim, Nürburgring).
- Collecte OpenF1 V325 : 12 circuits, 72 tours de référence, 21 701 échantillons car_data et 22 087 échantillons GPS ; fichiers bruts conservés dans l'artefact GitHub Actions.

## Règle de vérité
Le registre des 18 circuits est complet ; les mesures V183 des 18 circuits ne le sont pas. Aucune valeur auxiliaire, agrégée ou géométrique n'est convertie en distance de caractéristique. Les 9 résultats V183 broad restent la seule référence de distances. Le Japon conserve notamment 3 833,2 m en accélération sortie de virage et 4 438,7 m en relance.

## Vérification
`python V326/test_complete_18_circuit_registry_v326.py`
