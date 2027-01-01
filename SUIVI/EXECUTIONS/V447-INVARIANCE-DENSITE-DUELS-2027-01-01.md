# V447 — invariance à la densité d'échantillonnage des duels continus

Date : 1 janvier 2027

## Changement
- Ajout dans `V446/test_three_circuit_continuous_duels_v446.py` d'un test de non-régression comparant les pas temporels 0,50 s et 0,25 s.
- Les six cas circuit/côté (Abu Dhabi, Zandvoort, Imola × intérieur/extérieur) doivent conserver la même décision d'acceptation et zéro intervalle balayé non résolu.
- Ajout d'un contrôle négatif : le pas 0,30 s est refusé car il ne divise pas exactement la durée de probe de huit secondes.

## Portée et limites
- Aucun moteur de course, profil de largeur, seuil de collision ou règle sportive n'est modifié.
- Les trajectoires restent des probes QA synthétiques ; les corridors Abu Dhabi/Imola restent provisoires et Zandvoort conserve des largeurs inconnues.
- Le test est commité mais n'a pas encore été exécuté par GitHub Actions au moment de ce rapport. Aucun résultat de test n'est revendiqué.

## Publication
- Commit : `1173fdb3f8f417f83ab95b57374ca3dbdcabf3ea`.
- Branche : `feature/v446-three-circuit-continuous-duels`.
- Base de référence : `main`, non modifiée.
