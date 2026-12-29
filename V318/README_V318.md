# V318 — Allocation exclusive des distances

Le module découpe les intervalles candidats à chaque frontière, puis attribue chaque mètre couvert à une seule caractéristique. Priorité conservée : freinage (fort/modéré), virage (rapide/lent), accélération (sortie de virage/relaunch).

Les portions non couvertes restent des trous : elles ne sont pas imputées. Les sous-types d'une même famille sont eux aussi exclusifs afin d'éviter le double comptage.

Les tests utilisent des intervalles synthétiques et vérifient la priorité, la conservation de la distance, les chevauchements, les trous et le rejet des entrées invalides.

Ce module ne transforme pas les mètres en secondes, ne calcule aucune note pilote et ne modifie aucun coefficient V4 ni aucune règle sportive. Il ne prouve pas la qualité de la télémétrie réelle : l'archive brute reste nécessaire pour une exécution sur les données des GP.
