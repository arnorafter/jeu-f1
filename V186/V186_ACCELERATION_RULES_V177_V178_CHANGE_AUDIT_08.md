# V186 — audit du changement de définition des deux accélérations entre V177 et V178 (diagnostic 08)

Date : 22/12/2026
Sources : `V177/README_V177.md`, `V177/event_based_six_features_v177.json`, `V178/README_V178.md`, `V178/reference_v178_seven_circuit_event_validation.json`.

## Constat

Les deux versions ne définissent pas les événements d'accélération de la même façon.

### V177 — anciennes zones

- Sortie de virage : accélération positive et hausse d'accélérateur d'au moins 10 points dans la zone post-virage V174 associée à un rayon <50 m.
- Relance : accélération positive et accélérateur ≥95 % dans la zone V174 associée aux rayons 50–100 m.
- V177 reconnaît déjà que la sortie de virage est trop restrictive : Silverstone ne produit que 15,967 m sur six tours. La documentation indique explicitement que la séparation issue du seuil géométrique de 50 m doit être retravaillée.

### V178 — définition retenue pour les sept circuits

- Sortie de virage : accélération lissée positive et accélérateur moyen de l'intervalle ≥60 % dans les 250 m suivant le virage lent précédent (classe de rayon <80 m).
- Relance : accélération lissée positive et accélérateur ≥95 % dans les 120 m suivant le virage moyen précédent (classe de rayon 80–250 m).
- Canada et Japon ont zéro sortie de virage sous cette définition ; ces zéros sont conservés sans imputation.
- Allocation exclusive : freinage → virage → accélération ; intervalle réparti selon la distance mesurée sur les portions traversées.

## Conséquence pour V186

Le premier classificateur V186 reçoit un champ `post_corner_zone` déjà attribué (`out_corner`, `relaunch`, `none`). Il ne construit pas lui-même les zones V178 depuis les portions géométriques, les rayons, l'abscisse curviligne et les distances 250 m / 120 m. Il utilise aussi un `throttle_delta_pct` requis mais ne l'applique pas dans la règle V178.

Il ne peut donc pas, dans son état actuel, être considéré comme une reproduction de V178. La règle V177 à seuil 50 m ne doit pas être réintroduite dans le moteur V178.

## Décision de reconstruction

Pour la suite, V186 doit :
1. construire les fenêtres postérieures à partir de la fin de la portion d'ancrage V178 (hypothèse de lecture littérale à tester contre le début de portion) ;
2. utiliser les rayons/classes V178 (<80 m pour sortie, 80–250 m pour relance) ;
3. limiter les fenêtres respectivement à 250 m et 120 m, avec traitement circulaire du tour ;
4. calculer l'accélération lissée à partir des vitesses réellement horodatées ;
5. calculer la moyenne de throttle sur l'intervalle physique, pas seulement sur un point ;
6. appliquer la priorité exclusive V178 avant d'accumuler les distances ;
7. conserver un journal des intervalles candidats, retenus et exclus.

Les valeurs 60 %, 95 %, 250 m, 120 m et les seuils de rayon ne sont pas recalibrés.

## Conclusion

Une partie de l'écart d'accélération du prototype provient du fait que les zones doivent être construites exactement selon la définition V178, qui remplace la zone V177 fondée sur le seuil 50 m. Ce diagnostic identifie une divergence de spécification, mais ne prétend pas encore avoir reproduit les volumes.

Aucun volume n'est promu. Aucun seuil V178, coefficient V4, note pilote ou règle sportive n'est modifié. Pas de calcul de secondes pilote et pas de travail sur Qualifications.
