# Critère 6 — recontrôle spatial complet sur les 18 tours témoins
Date : 2026-12-23
Branche : `v186-reconstructed-six-feature-engine`

## Méthode et portée
Réexécution exploratoire indépendante en JavaScript sur les 18 tours (6 Bahreïn, 6 Silverstone, 6 Spa), avec les données GPS/car_data du dépôt et les centerlines TUMFTM. La boucle ICP reprend les paramètres du script de référence : 8 rotations initiales espacées de 45°, correspondances au point de centerline le plus proche, conservation des 85 % meilleures correspondances, transformation rigide Kabsch, 40 itérations max.

Après alignement, les positions GPS sont projetées sur les segments de la centerline (et non seulement sur les sommets). L'abscisse curviligne est déroulée dans le sens de progression ; le contrôle de monotonie et la progression sur un tour sont calculés. La synchronisation temporelle reprend la limite de 0,75 s entre échantillons GPS pour valider l'interpolation car_data.

**Limite importante :** c'est une réimplémentation JavaScript indépendante, pas l'exécution du script Python/SciPy de référence. Elle sert de contrôle croisé, pas de validation finale du pipeline.

## Résultats géométriques
| Circuit | Tours | RMSE max segment (m) | P95 max (m) | Progression min–max | Échantillons non monotones |
|---|---:|---:|---:|---:|---:|
| Bahreïn | 6 | 3,32 | 6,53 | 99,37–99,70 % | 0 |
| Silverstone | 6 | 4,22 | 8,69 | 99,35–99,77 % | 0 |
| Spa | 6 | 2,74 | 5,68 | 99,34–99,95 % | 1 |

La projection segmentée confirme donc les bons alignements observés lors du contrôle précédent. Les 18 tours parcourent environ 99,3 à 100 % de leur centerline, dans le sens attendu. Un seul échantillon local non monotone apparaît sur Spa_11.

## Synchronisation GPS / car_data et événements
| Circuit | Tours | Couverture car_data valide minimale | Écart GPS maximal observé | Événements candidats |
|---|---:|---:|---:|---:|
| Bahreïn | 6 | 97,67 % | 1,180 s | 37 |
| Silverstone | 6 | 98,45 % | 0,940 s | 28 |
| Spa | 6 | 98,33 % | 1,239 s | 33 |
| **Total** | **18** | — | — | **98** |

Les événements sont détectés sur les transitions accélérateur <20 % vers ≥20 %, jusqu'au premier échantillon lissé à ≥95 %, durée 0,2–3 s, frein inactif sur toute la fenêtre. La médiane des inversions de throttle reste nulle sur les trois circuits. C'est un signal de diagnostic à examiner, pas un score de maîtrise.

## Réserves restantes
- Les écarts GPS maximaux dépassent 0,75 s sur certains tours, même si les échantillons interpolés invalides sont exclus et que la couverture reste élevée.
- Le P95 maximal atteint 8,69 m à Silverstone ; les positions restent donc moins précises sur certaines portions.
- Les 98 événements sont des candidats techniques. Ils ne constituent ni un classement, ni une note, ni des secondes gagnées/perdues.
- Il faut encore comparer la sortie du script Python/SciPy officiel à cette réimplémentation, puis contrôler la répétabilité des événements sur des portions réellement homologues et leur sens physique avant de valider la caractéristique.

## Conclusion
**Statut : alignement et projection segmentée techniquement prometteurs ; critère 6 toujours NON VALIDÉ pour la comparaison des pilotes.** Le diagnostic précédent à 18–20 m était erroné ; le contrôle segmenté actuel donne des RMSE max de 2,74 à 4,22 m. Les 98 événements ne sont pas convertis en performance pilote.

Aucun coefficient V4, note pilote gelée, paramètre pneus/trafic ou caractéristique déjà validée n'a été modifié.
