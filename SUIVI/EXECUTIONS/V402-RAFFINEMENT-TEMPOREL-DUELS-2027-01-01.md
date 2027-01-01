# V402 — raffinement temporel adaptatif des duels sur géométrie Hockenheim — 1 janvier 2027

## Objectif
Réduire le risque de manquer un chevauchement entre deux échantillons V401 en insérant des observations synchronisées selon la variation du vecteur relatif des centres des deux voitures, après projection sur le centreline réel.

## Changement additif
- Nouveau module `V402/track_duel_temporal_refinement_v402.py`.
- Les centres attaquant/défenseur sont projetés dans le plan XY via le centreline V393.
- Chaque intervalle est subdivisé selon le déplacement du vecteur relatif, avec un pas maximal fourni explicitement par l'appelant.
- Les 18 flux sont interpolés sur exactement les mêmes timestamps ; les dimensions véhicule restent explicites et sont transmises à l'audit SAT V393.
- V393, V394, V395 et V401 restent inchangés.

## Portée et limites
Cette méthode améliore le dépistage temporel sous hypothèse d'interpolation linéaire entre les observations source. Elle n'est pas une certification mathématique de collision continue, ne modélise pas le yaw physique et ne remplace pas le moteur actif. Le résultat expose explicitement `continuous_collision_certified=False`. Le pas d'échantillonnage est une entrée de validation, pas une constante F1 ou une règle sportive.

## Tests ajoutés
- Raffinement sur six stations Hockenheim couvrant plusieurs sections du circuit.
- Synchronisation stricte des 18 flux.
- Rejet des pas nuls, négatifs ou non finis.
- Régression V401/V393/V394/V395 et compilation Python dans le workflow dédié.

## Validation
Le workflow GitHub Actions V402 est déclenché sur cette branche et sur la pull request. Résultat à confirmer après exécution ; aucun test local n'est revendiqué.

## Gouvernance
Aucun paramètre sportif, coefficient, dimension de référence, chrono, règlement, résultat historique ou statut de production n'est modifié. Hockenheim reste un candidat de recherche en attente de validation runtime. Aucun merge, déploiement, paiement ou activation de facturation.
