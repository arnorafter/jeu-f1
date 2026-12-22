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


## Extension V181 — cohérence du parcours GPS et géométrie

L’archive V180 a également été contrôlée au niveau des distances GPS. Les positions OpenF1 utilisent un repère cartésien à origine arbitraire ; la documentation ne précise pas l’unité des coordonnées. L’hypothèse 0,1 m par unité rend les distances échantillonnées cohérentes avec les longueurs de référence (écarts observés de -0,93 % à -2,52 %), mais reste une hypothèse de contrôle, pas une transformation géodésique validée. Les corrélations entre vitesse GPS dérivée et vitesse car_data sont comprises entre 0,685 et 0,828 selon le circuit ; elles servent uniquement de diagnostic de cohérence.

Neuf centerlines sont à moins de 1 % de leur longueur de référence : Mexique, Canada, Brésil, Australie, Espagne, Autriche, Japon, Austin et Chine. Canada, Autriche et Japon sont déjà couverts par V178. Les six nouveaux candidats sont donc **Mexique, Brésil, Australie, Espagne, Austin et Chine**. Si les alignements GPS/centerline passent les contrôles, la couverture pourrait atteindre 13 circuits.

- Abu Dhabi : centerline +5,029 % — exclu en l’état.
- Imola : seulement 84 points géométriques — exclu pour la courbure détaillée.
- Zandvoort : +1,35 % — en attente de validation de la variante.

Ces résultats ne remplacent pas la projection GPS sur les centerlines. Aucun volume physique des six familles n’est encore validé par cette extension.
