# V317 — Diagnostics de qualité de projection GPS

## Livrable
- `projection_quality_diagnostics_v317.py` : diagnostic indépendant de la distance projetée sur la ligne centrale.
- `test_projection_quality_diagnostics_v317.py` : tests sur trajectoires synthétiques propres, avec plateaux, retours arrière, grands sauts et entrées invalides.

## Mesures produites
Nombre et part d'intervalles en plateau (seuil par défaut 0,05 m), retours arrière, grands sauts (> 25 % de la longueur du circuit), étendue curviligne, couverture de longueur et RMSE des résidus de projection.

## Interprétation et limites
Les indicateurs signalent les anomalies sans lisser, corriger ou réécrire la trajectoire. Les seuils sont des seuils de diagnostic, pas des paramètres du jeu. Les tests sont synthétiques : aucune valeur n'est présentée comme une mesure de télémétrie réelle. L'analyse réelle exige toujours l'archive brute OpenF1 et le classeur de géométrie source.

## Gouvernance
Aucun score pilote, coefficient V4, réglage, caractéristique voiture/moteur, règle sportive ou résultat de course n'est modifié. Aucune Q3 n'est introduite. Aucun fichier historique n'est remplacé.
