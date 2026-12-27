# V183 — comparaison des définitions des six volumes chronométriques

## Périmètre mesuré

V183 reprend les neuf circuits admis par le contrôle GPS/centerline V182 : Australie, Autriche, Espagne/Barcelone, Brésil, Canada, Chine, Japon, Mexique et Austin. Six circuits sont nouveaux par rapport à V178 ; trois (Autriche, Canada, Japon) permettent une comparaison avec les volumes V178. Le périmètre contient 54 tours, six par circuit.

Sources :
- Archive brute OpenF1 V180, workflow `51145620029`, artefact `v180-openf1-qualifying-raw`, SHA-256 `0094b6dd006b874685969ee534d69a0508d5c911b171ef2fdd7922a181192dc6`.
- Géométrie `Calcul_geometrie_portions_18_circuits_v1.xlsx`, SHA-256 `91e1d41b22943d239a314f926a954841c601616e7dce7cc2e75670fe4d0d969e`.
- Alignement de référence : `V182/alignment_audit_v182_summary.json`.

Les pilotes 2024 sont des instruments de mesure du circuit, pas des pilotes du jeu.

## Méthode commune

- Synchronisation GPS et `car_data` par horodatage.
- Projection GPS sur la centerline, puis progression le long du tour.
- Fenêtre télémétrique centrée d’environ une seconde ; fenêtre retenue entre 0,75 et 1,25 s, sans intervalle interne supérieur à 0,75 s.
- Freinage actif si au moins 50 % des échantillons de la fenêtre indiquent le frein ; décélération positive. Seuil fort/moyen conservé à 22,222222 m/s², sans recalibrage.
- Virages rapides/lents affectés d’après la classe géométrique de la portion.
- Chaque intervalle `car_data` valide est affecté une seule fois ; s’il traverse plusieurs portions, sa distance mesurée par la vitesse est répartie selon la progression GPS. Priorité : freinage, virage, accélération.
- Les deux définitions d’accélération sont évaluées indépendamment pour ne pas mélanger leurs volumes.

## Deux définitions comparées

**Strict — héritage V177**
- Sortie de virage : accélération positive et hausse d’accélérateur d’au moins 10 points, dans les 120 m après une portion de rayon médian inférieur à 50 m.
- Relance : accélération positive et accélérateur moyen au moins égal à 95 %, dans les 120 m après une portion de rayon médian de 50 à 100 m.

**Large — héritage V178**
- Sortie de virage : accélération positive et accélérateur moyen au moins égal à 60 %, dans les 250 m après une portion de rayon médian inférieur à 80 m.
- Relance : accélération positive et accélérateur moyen au moins égal à 95 %, dans les 120 m après une portion de rayon médian de 80 à 250 m.

## Résultat global sur les neuf circuits

| Mesure | Strict V177 | Large V178 |
|---|---:|---:|
| Famille 1 : freinages + sortie de virage | 46 186,7 m (39,28 %) | 67 226,8 m (41,19 %) |
| Famille 2 : virages + relance | 71 397,1 m (60,72 %) | 95 986,3 m (58,81 %) |
| Sortie de virage | 7 805,6 m | 28 845,8 m |
| Relance | 13 966,9 m | 38 556,0 m |

Le choix de définition modifie fortement les volumes d’accélération. La famille 2 reste majoritaire en volume brut dans les deux scénarios. Aucun coefficient de normalisation n’est appliqué : ces distances ne sont pas encore des gains/pertes en secondes.

## Contrôle croisé avec V178

Sur les trois circuits communs, les distances de virage rapide sont proches de V178 (écarts de -2,7 % à -1,3 %). Les virages lents sont inférieurs de 12 à 16 % dans cette version V183 corrigée. Les freinages restent plus élevés de 5 à 17 % selon la classe. Les sorties de virage restent divergentes : V183 en détecte au Canada et au Japon alors que V178 en avait zéro ; l’Autriche est supérieure de 65 %. Les relances varient de -35,5 % à +24,1 %.

Les RMSE maximaux de projection V183 restent entre 1,815 m et 7,519 m sur les neuf circuits, cohérents avec les ordres de grandeur du contrôle V182. Une correction importante a été apportée : la progression GPS conserve maintenant sa phase absolue sur la centerline. La remettre artificiellement à zéro au premier point GPS décalait toutes les frontières de portions quand le tour commençait ailleurs que le point 0 du tracé. Cela corrige une partie de l’écart sur les virages, mais pas les zones d’accélération.

## Décision de gouvernance

- Ne pas choisir définitivement entre V177 strict et V178 large à ce stade.
- Ne pas normaliser les familles et ne pas modifier les coefficients V4.
- Ne pas calculer les secondes par pilote avant la réconciliation des volumes et la récupération de la source traçable des six notes pilotes.
- Ne pas commencer la caractéristique `Qualifications` avant validation des six critères chronométriques sur 18 pilotes et 18 GP.

## Reproduction

Le script `v183_event_definition_comparison.py` prend l’archive ZIP brute V180 et le classeur géométrique indiqué ci-dessus. Il génère `v183_event_definition_comparison_v183.json`. Le test `test_v183_event_definition_comparison.py` vérifie l’alignement synthétique, les zones post-corner, le seuil gelé et les invariants de non-double-comptage du résultat archivé. Le contrôle CI exécute les tests unitaires ; la reproduction complète nécessite l’artefact V180 et le classeur géométrique référencés ci-dessus.


## Découverte de réconciliation sur les circuits communs

J’ai vérifié les six couples pilote/tour 2024 sélectionnés sur Canada, Japon et Autriche : ils sont **identiques** entre V178 et l’inventaire V180 utilisé par V183. Le classeur géométrique est également le même (SHA-256 identique). Les écarts ne viennent donc ni d’une sélection de tours différente, ni d’une autre géométrie.

La divergence se situe dans le traitement : construction des fenêtres temporelles, affectation des intervalles aux portions ou limites exactes des zones post-virage. Exemple : V178 ne détecte aucune sortie de virage au Canada et au Japon, alors que le calcul exploratoire V183 en détecte. Les virages lents sont désormais 12 à 16 % plus bas après correction de la phase GPS. **V183 ne reproduit donc pas encore fidèlement V178.**

La prochaine étape est de reproduire le traitement V178 à partir des mêmes couples pilote/tour, en auditant chaque intervalle et chaque portion avant de retenir une définition. Les résultats actuels restent exploratoires et ne sont pas injectés dans le calcul des notes pilotes.
