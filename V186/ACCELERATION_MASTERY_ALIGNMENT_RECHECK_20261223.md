# Critère 6 — contre-vérification de l’alignement GPS / centerline
Date : 2026-12-23
Branche : `v186-reconstructed-six-feature-engine`

## Objet
Reprendre les 18 tours témoins (6 Bahreïn, 6 Silverstone, 6 Spa) pour vérifier si les fortes erreurs du diagnostic indépendant précédent provenaient des données ou de l’implémentation de l’alignement.

## Méthode
- Relecture du script de référence `analyze_acceleration_mastery_spatial_v186.py`.
- Reprise des données GPS OpenF1 et des trois centerlines TUMFTM du dépôt.
- Réimplémentation JavaScript indépendante de la boucle ICP du script : 8 rotations initiales (45°), correspondances au point de centerline le plus proche, conservation des 85 % meilleures correspondances, transformation rigide de Kabsch, 40 itérations maximum et même critère d’arrêt.
- Contrôle calculé ici : distance GPS-aligné / sommet de centerline le plus proche. Ce contrôle n’est pas encore la projection segmentée complète du script Python et ne remplace pas son exécution SciPy.

## Résultats
| Circuit | Tours | Score ICP médian (m) | RMSE médiane aux sommets (m) | RMSE max (m) | P95 max (m) |
|---|---:|---:|---:|---:|---:|
| Bahreïn | 6 | 2,79 | 3,61 | 3,63 | 6,69 |
| Silverstone | 6 | 3,36 | 4,40 | 4,46 | 8,69 |
| Spa | 6 | 2,30 | 3,08 | 3,10 | 5,95 |

Les métriques précédentes (RMSE de 18,74 à 20,53 m) ne sont pas reproduites. La réplication de la boucle ICP donne un ajustement nettement meilleur et cohérent entre les six tours de chaque circuit.

## Conclusion
Le diagnostic précédent était affecté par une erreur dans la réimplémentation JavaScript exploratoire de l’alignement. Il ne faut donc pas conclure que les trajectoires GPS ou les centerlines sont intrinsèquement inutilisables.

**Statut : alignement prometteur, critère 6 toujours NON VALIDÉ.** La mesure ci-dessus utilise les distances aux sommets, pas les distances aux segments du script Python. Il reste à exécuter le script Python/SciPy de référence et à vérifier la projection segmentée, le sens de progression, la synchronisation GPS/car_data et les répétitions spatiales avant de comparer les pilotes. Aucun score, gain en secondes ou coefficient pilote n’est calculé.

## Protection des paramètres
Aucun coefficient V4, note pilote gelée, paramètre pneus/trafic ou autre caractéristique gelée n’a été modifié.
