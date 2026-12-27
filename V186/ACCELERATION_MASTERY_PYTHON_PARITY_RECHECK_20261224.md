# Critère 6 — contre-vérification du pipeline Python/SciPy (24 décembre 2026)

Branche : `v186-reconstructed-six-feature-engine`

## Ce qui a été fait
Le script officiel `V186/analyze_acceleration_mastery_spatial_v186.py` a été relu intégralement et ses étapes critiques ont été réimplémentées en JavaScript sur les 18 tours témoins :
- alignement ICP avec 8 orientations, 85 % des correspondances retenues et transformation rigide Kabsch ;
- projection GPS sur les segments de centerline, recherche locale des 8 segments candidats ;
- déroulement de l'abscisse curviligne dans le sens de progression ;
- interpolation GPS/car_data avec exclusion des intervalles GPS >0,75 s ;
- détection des transitions accélérateur <20 % vers ≥20 %, jusqu'au premier échantillon médian ≥95 %, durée 0,2–3 s et frein inactif sur toute la fenêtre.

**Limite de preuve :** l'environnement disponible n'a pas exécuté le fichier Python avec NumPy/SciPy. Le résultat ci-dessous est une réimplémentation JavaScript indépendante, avec GPS échantillonné tous les cinq points pour l'ICP et index spatial en grille ; ce n'est pas une sortie officielle Python/SciPy. Elle permet un contrôle de cohérence mais ne remplace pas le run de référence.

## Résultat géométrique — 18 tours
| Circuit | Tours | Score ICP médian (m) | RMSE segment max (m) | P95 segment max (m) | Progression min–max |
|---|---:|---:|---:|---:|---:|
| Bahreïn | 6 | 2,79 | 3,48 | 6,88 | 99,37–99,70 % |
| Silverstone | 6 | 3,27 | 4,34 | 8,52 | 99,35–99,77 % |
| Spa | 6 | 2,29 | 3,22 | 6,49 | 99,34–99,95 % |

Un seul échantillon projeté non monotone apparaît sur Spa_11. La projection est géométriquement cohérente sur les 18 tours et confirme les résultats antérieurs ; les valeurs diffèrent légèrement du précédent replay car la recherche locale et l'ICP ont été rapprochés du script officiel.

## Synchronisation
La couverture car_data valide minimale est :
- Bahreïn : 97,67 % ; écart GPS maximal 1,180 s ;
- Silverstone : 98,45 % ; écart GPS maximal 0,940 s ;
- Spa : 98,33 % ; écart GPS maximal 1,239 s.

Les points situés dans les intervalles >0,75 s sont exclus de l'interpolation. La couverture restante est élevée, mais les grands trous locaux justifient de garder un contrôle de qualité par événement.

## Détection d'événements
La réimplémentation retrouve 98 événements candidats : 37 à Bahreïn, 28 à Silverstone et 33 à Spa. La médiane des inversions de throttle est nulle sur les trois circuits.

Ces 98 événements ne démontrent pas la qualité de maîtrise : ils ne sont ni un score ni une mesure comparative de pilote. Le signal est insuffisamment discriminant à ce stade ; les zones répétées et l'homologie spatiale doivent être vérifiées avant toute agrégation.

## Conclusion
**Critère 6 : NON VALIDÉ.** La géométrie est désormais prometteuse et la détection se reproduit à 98 événements dans une réimplémentation indépendante, mais :
1. le vrai script Python/SciPy n'a pas été exécuté ;
2. les trous GPS >0,75 s imposent des exclusions locales ;
3. les inversions médianes nulles ne permettent pas de conclure à une différence de maîtrise ;
4. aucun résultat pilote ni gain/perte en secondes n'est calculé.

Aucun coefficient V4, note pilote gelée, paramètre pneus/trafic ou caractéristique gelée n'a été modifié. Pas de service payant et aucun changement sur Render production.
