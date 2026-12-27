# V184 — contre-audit de la géométrie de Zandvoort

V182 rejetait le centreline Bacinger de Zandvoort (119 points, RMSE >30 m). Le dépôt contient aussi un centreline TUMFTM de 864 points dans V141. V184 compare cette source alternative aux six tours GPS originaux 2024, sans ajustement d’échelle.

Le contrôle réutilise les mêmes seuils V182 : RMSE maximal 10 m, couverture de ligne médiane 95 %, cohérence de direction 95 %, longueur à ±1 % pour PASS et ±2 % au maximum pour un statut conditionnel.

Ce contre-audit ne promeut pas automatiquement Zandvoort. Il ne fait que mesurer si la source alternative mérite une revue de tracé ; aucune chrono ou règle de jeu ne change.

## Résultat mesuré — six tours GPS 2024

La géométrie TUMFTM V141 de 864 points est nettement mieux alignée que la source Bacinger V182 : RMSE maximal **4,355 m**, couverture minimale **98,727 %**, cohérence de direction minimale **99,636 %** sur les six tours originaux.

La longueur calculée est **4 316,484 m**, soit **+1,350 %** par rapport à la référence GeoJSON 4 259 m. Le statut reste donc **conditional_layout_check**, conformément au seuil V182 (au-delà de 1 % et jusqu’à 2 %). Ce résultat n'autorise pas encore à promouvoir Zandvoort comme géométrie calibrée ; une vérification de tracé/longueur est requise. Aucun ajustement d'échelle n'a été appliqué.

Le rapport complet est conservé dans `zandvoort_tumftm_alignment_v184.json`. GitHub Actions V86 [run 52168637981](https://github.com/arnorafter/jeu-f1/actions/runs/52168637981) : **529 tests réussis, 1 ignoré, 8 sous-tests réussis** ; l'audit V184 utilise les six fichiers GPS originaux récupérés depuis l'artefact V180.
