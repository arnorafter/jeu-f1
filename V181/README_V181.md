# V181 — audit d’intégrité des flux bruts V180

## Objet
Contrôler l’archive brute du workflow V180 avant tout recalage géométrique ou segmentation chronométrique. Cette livraison est un audit d’intégrité des deux flux, pas une validation physique.

## Source
- Workflow GitHub Actions : [51137541833](https://github.com/arnorafter/jeu-f1/actions/runs/51137541833)
- Artefact : `v180-openf1-qualifying-raw`
- SHA-256 de l’archive : `ef674f9e218d89845bc9dfd392f3c8ed910c118112145e555044b79fe98e575d`
- Rapport compact : `V181/v180_raw_pair_integrity_v181.json`

## Résultats de l’audit
- 12 circuits × 6 tours = 72 paires `car_data/location`.
- 21 701 échantillons `car_data` et 22 087 positions GPS.
- 72/72 paires présentes ; identifiants pilote cohérents avec les dossiers.
- Aucun timestamp dupliqué dans les deux flux.
- Au moins 240 mesures `car_data` et 253 positions GPS par tour.
- Chevauchement temporel des échantillons `car_data` avec la fenêtre GPS : minimum 98,75 %, médiane 99,66 %.
- Intervalles au 95e percentile : au plus 0,440 s pour `car_data` et 0,421 s pour GPS.
- Des trous isolés atteignent 1,200 s et 1,221 s respectivement ; ils doivent rester exclus ou traités selon les règles de gap déjà définies, jamais interpolés aveuglément.

## Limite importante
L’intégrité temporelle des paires est satisfaisante, mais elle ne prouve pas l’alignement spatial. L’échelle/unité des coordonnées et leur projection doivent être contrôlées contre les centrelines officielles avant de calculer les volumes des six caractéristiques. Aucun RMSE géométrique n’est annoncé par V181.

## Étape suivante
Raccorder les 12 circuits à leurs centrelines exactes, vérifier le système d’unités et mesurer l’erreur GPS/centreline tour par tour. Ensuite seulement, reprendre la segmentation exclusive des six familles et contrôler les volumes par circuit et à l’échelle des 18 GP.

## Gouvernance
Les pilotes 2024 restent des échantillons de mesure. Aucun score des 18 pilotes du jeu, seconde, classement, coefficient ou paramètre sportif n’est calculé ou modifié. La caractéristique « Qualifications » du jeu n’est pas commencée.

## Reproduction
`PYTHONPATH=. python -m pytest -q V181/test_v180_raw_pair_integrity_v181.py`
