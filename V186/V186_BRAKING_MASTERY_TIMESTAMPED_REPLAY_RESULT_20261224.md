# V186 — Rejeu réel horodaté de la maîtrise du freinage — 24 décembre 2026

## Source et périmètre

Rejeu effectué sur le fichier brut déjà archivé dans le dépôt :
`V186/raw_braking_mastery_18_laps/raw_car_data_18_laps.json`.

- 18 fenêtres de tours témoins : 6 Bahreïn, 6 Silverstone, 6 Spa.
- 6 546 échantillons car_data relus.
- Aucun téléchargement ni extrapolation supplémentaire.
- Analyse indépendante en JavaScript sur les timestamps réels du fichier. Ce rejeu vérifie la logique temporelle et la sensibilité du signal ; il ne prétend pas être l'exécution du script Python dans GitHub Actions.

## Détection temporelle

Règles appliquées :
- frein actif si `brake >= 50` ;
- événement coupé au relâchement du frein ;
- événement également coupé si l'écart temporel dépasse 0,75 s ;
- minimum 4 échantillons ;
- dérivées uniquement entre échantillons consécutifs de l'événement ;
- vitesse convertie de km/h en m/s ;
- aucun échantillon inactif retiré à l'intérieur d'un événement, aucune interpolation GPS.

Résultat :
- 112 événements retenus ;
- 911 échantillons dans ces événements ;
- 3 ruptures temporelles >0,75 s détectées ;
- aucun échantillon sans vitesse dans les données parcourues.

Répartition des événements : Bahreïn 42, Silverstone 30, Spa 40. Les durées médianes par événement sont respectivement 1,681 s, 1,639 s et 2,280 s.

## Test de robustesse au lissage

Pour chaque tour, le jerk absolu a été calculé après lissage médian de la décélération avec fenêtres 3, 5 et 7 échantillons. Les événements valides ont été agrégés par médiane au niveau du tour. Les rangs sont comparés uniquement à l'intérieur de chaque circuit.

| Circuit | Accord rangs 3–5 | Accord rangs 3–7 | Accord rangs 5–7 |
|---|---:|---:|---:|
| Bahreïn | 53,3 % | 60,0 % | 26,7 % |
| Silverstone | 100,0 % | 60,0 % | 60,0 % |
| Spa | 53,3 % | 46,7 % | 80,0 % |

Les classements varient fortement selon le lissage. À Bahreïn, les fenêtres 5 et 7 ne concordent que sur 4 comparaisons de rang sur 15. À Spa, les fenêtres 3 et 7 ne concordent que sur 7/15. Silverstone est plus stable entre 3 et 5, mais pas lorsque la fenêtre 7 est utilisée.

## Conclusion

Le correctif temporel permet de produire des événements sans comprimer les périodes non freinées et sans dériver à travers les trous. En revanche, **la métrique de jerk reste trop sensible au lissage pour servir de mesure de maîtrise**. Elle ne démontre pas une qualité de pilotage indépendante de la performance de freinage n°1.

Les 18 tours proviennent de pilotes OpenF1 2024 et ne représentent pas les 18 pilotes du jeu. Il n'y a pas de correspondance automatique autorisée vers le roster du jeu. Le test ne neutralise pas non plus les différences de voiture, pneus, carburant, réglages, trafic et conditions de piste.

**Décision : critère 2 « maîtrise du freinage » NON VALIDÉ.** Le proxy jerk est rejeté comme score chronométrique dans sa forme actuelle. Ne produire ni note pilote, ni classement final, ni gain/perte en secondes. Les données et diagnostics restent archivés.

## Suite

Le seul axe restant raisonnable est un test ciblé des indicateurs de contrôle de relâchement et de ré-appui sur les mêmes zones de piste, sans utiliser le pic de décélération ni le jerk comme score. Si le signal binaire ne permet pas de distinguer ces comportements de façon répétable, le critère devra être déclaré non mesurable avec cette télémétrie plutôt que forcé dans le moteur.

Aucun coefficient V4, note pilote, caractéristique gelée, paramètre pneus/trafic ou réglage moteur n'a été modifié.
