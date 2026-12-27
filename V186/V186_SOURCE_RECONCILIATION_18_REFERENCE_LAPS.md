# V186 — rapprochement des sources V178/V180 et alignement des 18 tours témoins

Date : 22/12/2026

## Résultat principal

Le ZIP brut de l'artefact GitHub Actions V180 (run 51137541833) contient exactement les 18 couples pilote/tour listés dans le manifeste V178 pour Canada, Japon et Autriche. Aucun couple ne manque et aucun tour supplémentaire n'est utilisé pour ce contrôle.

| Circuit | Couples V178 retrouvés | RMSE max | Couverture centreline min | Cohérence direction min |
|---|---:|---:|---:|---:|
| Canada | 6/6 | 3,839 m | 98,509 % | 100,000 % |
| Japon | 6/6 | 2,316 m | 98,622 % | 99,714 % |
| Autriche | 6/6 | 4,344 m | 98,958 % | 100,000 % |
| **Total** | **18/18** | **4,344 m** | **98,509 %** | **99,714 %** |

Tous les 18 tours passent les critères d'alignement utilisés : RMSE <10 m, couverture ≥95 %, cohérence de direction ≥95 %.

## Couples exacts vérifiés

- Canada : 63/19, 44/19, 1/26, 4/22, 81/26, 3/24.
- Japon : 1/11, 11/11, 4/9, 55/8, 14/11, 81/8.
- Autriche : 1/17, 4/19, 81/16, 63/17, 55/17, 44/17.

Les numéros désignent exclusivement les pilotes d'instrumentation 2024 et les numéros de tours de la séance ; ils ne sont pas le roster du jeu.

## Méthode de contrôle géométrique

- Coordonnées OpenF1 x/y converties en mètres par le facteur fixe 0,1.
- Centerlines extraites de `Calcul_geometrie_portions_18_circuits_v1.xlsx`.
- Alignement rigide 2D (rotation + translation), multi-départs sur huit rotations, ICP avec ajustement robuste sur les 85 % de distances les plus faibles.
- Aucun ajustement d'échelle, aucune interpolation GPS et aucune déformation de piste.
- Métriques RMSE et p95 calculées sur tous les points après alignement ; couverture et sens de progression mesurés sur la centerline.

## Réserve de provenance

Le SHA-256 du ZIP V180 est `ef674f9e218d89845bc9dfd392f3c8ed910c118112145e555044b79fe98e575f`. Le manifeste V178 cite un autre SHA-256 pour `DONNEES_F1_COMPLETES_RESULTATS.zip` : `cf65f98ae2b3612ab066eace5baac57573531b94406449a5737bcf3a2f9a5d10`.

Les 18 couples pilote/tour et les durées officielles sont concordants, mais l'identité binaire des archives n'est pas établie. V180 est donc une source candidate permettant de reprendre les mêmes échantillons, pas une preuve que l'archive est octet pour octet celle de V178.

## Ce que ce résultat valide — et ne valide pas

**Validé :** récupération des 18 tours témoins, correspondance exacte des identifiants pilote/tour, qualité de l'alignement GPS/centerline pour ces tours.

**Non validé :** synchronisation temporelle GPS/car_data selon la procédure historique, projection de chaque intervalle sur les portions successives, lissage exact de la décélération/accélération, découpage des intervalles traversant les frontières de portions, volumes des six caractéristiques et reproduction des valeurs V178.

Le prochain travail est le calcul de l'abscisse curviligne GPS par projection sur segments de centerline, son interpolation temporelle vers car_data, puis l'allocation unique des intervalles aux portions. Aucune valeur de référence ne sera forcée.

## Garde-fous

Aucun calcul de secondes pilote, aucune modification des coefficients V4, des notes, des règles sportives ou des données des 18 pilotes du jeu. La caractéristique Qualifications reste hors périmètre.
