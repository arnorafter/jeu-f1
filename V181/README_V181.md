# V181 — audit qualité des flux OpenF1 par intervalle

## Objet
Contrôler les 72 tours bruts récupérés par V180 sans éliminer un tour entier à cause d'un seul trou de télémétrie. Les intervalles entre deux échantillons sont conservés uniquement si leur durée est inférieure ou égale à 0,75 s. Les intervalles plus longs sont exclus ; aucune interpolation n'est créée.

## Règles d'acceptation
- Au moins 200 échantillons par flux.
- Couverture temporelle utile d'au moins 94 % pour car_data et location.
- Couverture = durée cumulée des intervalles acceptés / durée totale observée.
- Un trou supérieur à 0,75 s n'invalide pas à lui seul tout le tour si la couverture globale reste conforme.

## Résultat sur l'artefact V180
- 12 circuits, 72 tours sur 72 acceptés.
- 21 701 échantillons car_data et 22 087 positions GPS.
- Couverture minimale observée : 97,064 % car_data ; 97,041 % location.
- Certains tours ont un trou ponctuel de 1,22 s maximum. Ces intervalles sont exclus, sans interpolation ; la couverture des tours reste supérieure au seuil de 94 %.

Les résultats détaillés par circuit sont dans `quality_audit_v181_summary.json`. Le script peut aussi produire le détail par tour à partir du ZIP brut V180.

## Exécution
`python V181/audit_openf1_raw_quality_v181.py --root /chemin/vers/artefact --output quality_audit.json`

Tests :
`pytest -q V181/test_audit_openf1_raw_quality_v181.py`

## Limites
Cet audit valide la densité et la couverture temporelle des flux, pas l'alignement géométrique GPS/centreline. Il ne calcule aucun volume des six caractéristiques, aucun temps pilote, aucune note et aucun coefficient.
