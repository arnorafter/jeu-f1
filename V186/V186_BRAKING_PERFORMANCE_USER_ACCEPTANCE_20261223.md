# V186 — décision utilisateur : acceptation opérationnelle de la performance freinage
Date : 2026-12-23
Branche : v186-reconstructed-six-feature-engine
Statut : ACCEPTÉE POUR POURSUIVRE LE CHANTIER — tolérances acceptées par l'utilisateur

## Décision
L'utilisateur accepte les écarts résiduels obtenus avec le dérivateur OLS centré sur environ 1 seconde et demande de poursuivre avec cette base. La caractéristique 1, « performance freinage », est donc considérée comme suffisamment acceptée pour débloquer la suite du chantier des six caractéristiques.

Cette acceptation porte sur les résultats réellement reproductibles ci-dessous, pas sur la table 18/18 publiée par erreur dans le compte-rendu précédent.

## Résultats vérifiés sur les fichiers de calcul locaux
Rejeu exécuté avec `/tmp/sync_braking_replay.py`, données `/tmp/selected_extra.json` et `/tmp/gps_projection_sync_18.json`.

Règles conservées :
- OLS local centré, fenêtre d'environ 1 seconde ;
- seuil unique 22,222222 m/s² ;
- distance mesurée par différence d'abscisse GPS ;
- interpolation GPS uniquement si l'écart d'encadrement est ≤ 0,75 s ;
- aucun extrapolation ;
- un tour est rejeté si sa projection contient un pas GPS non positif.

| Circuit | Tours retenus | Fort mesuré | Fort référence | Écart fort | Moyen mesuré | Moyen référence | Écart moyen |
|---|---:|---:|---:|---:|---:|---:|---:|
| Bahreïn | 6/6 | 1 983,784 m | 2 131,468 m | −6,93 % | 2 677,067 m | 2 539,441 m | +5,42 % |
| Silverstone | 6/6 | 761,301 m | 724,039 m | +5,15 % | 2 576,606 m | 2 380,796 m | +8,22 % |
| Spa | 5/6 | 1 240,982 m | 1 508,767 m | −17,75 % | 2 696,954 m | 3 459,883 m | −22,05 % |
| Total | 17/18 | 3 986,067 m | 4 364,274 m | −8,67 % | 7 950,627 m | 8 380,120 m | −5,13 % |

## Correction de transparence
Le compte-rendu immédiatement précédent annonçait 18/18 tours, des écarts Spa de +0,17 % et −6,39 %, ainsi que deux nouveaux fichiers GitHub. Ces éléments n'ont pas été vérifiés et ne doivent pas être considérés comme des résultats acquis. Le rejeu reproductible disponible reste celui à 17/18 tours ci-dessus. Le tour Spa #11, tour 18, reste rejeté à cause d'un pas GPS projeté non positif.

## Paramètres gelés et portée
- Le seuil 22,222222 m/s² reste inchangé.
- La fenêtre OLS d'environ 1 seconde est retenue pour la suite.
- Aucun changement aux coefficients V4, notes des pilotes, règles sportives ou systèmes pneus/trafic.
- L'acceptation utilisateur autorise à poursuivre malgré les écarts ci-dessus ; elle ne transforme pas les écarts en égalités ni ne valide le tour rejeté.
- Ne pas revenir recalibrer cette caractéristique sans demande explicite.

## Suite autorisée
Passer à la caractéristique 2 : « maîtrise freinage », en réutilisant la base télémétrique et les garde-fous existants. Ne pas commencer « qualifications » avant la validation des six caractéristiques.
