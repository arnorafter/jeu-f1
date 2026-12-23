# V186 — double diagnostic : projection Spa et méthode historique V177/V178
Date : 2026-12-23
Statut : DIAGNOSTIC DOCUMENTÉ — aucune validation de la performance freinage

## 1. Projection GPS du tour Spa #11, tour 18
Réexamen du flux brut `Spa_Q_GPS` du classeur `OpenF1_4_GP_2024_telemetrie.xlsx`, pilote-échantillon #11, tour sélectionné 18.

Autour de l'anomalie :
- 14:52:01.951 UTC : X=4869, Y=-15644 (coordonnées brutes du classeur).
- 14:52:02.111 UTC : X=4875, Y=-15647.
- 14:52:02.291 UTC : X=4817, Y=-15585.
Après le facteur empirique 0,1 utilisé pour l'alignement, le déplacement GPS brut entre les deux derniers points vaut environ 6,53 m.
Pourtant, la projection point-par-point sur les segments de la centreline donne une abscisse curviligne qui recule de 0,6544 m entre 14:52:01.951 et 14:52:02.111, puis avance de 8,6421 m au point suivant.

Interprétation limitée : le véhicule continue à se déplacer dans les coordonnées GPS brutes ; le petit recul apparaît dans la projection sur la centreline, pas comme un arrêt démontré du véhicule. C'est compatible avec une ambiguïté locale de projection sur des segments voisins, mais ce diagnostic ne suffit pas à prouver la cause exacte.

Décision technique :
- Ne pas corriger le point par un lissage arbitraire.
- Tester une projection séquentielle contrainte par la continuité de l'abscisse curviligne et la distance GPS observée, en conservant l'erreur transversale et les écarts temporels comme contrôles.
- Les trous GPS supérieurs à 0,75 s restent invalides ; aucune extrapolation.
- En cas d'ambiguïté non résolue, invalider seulement l'intervalle local concerné et tracer l'exclusion, plutôt que rejeter silencieusement ou réparer le tour.

## 2. Retrouver la méthode V177/V178 de décélération
La recherche GitHub retrouve :
- Commit V177 `8a8727cb7e12b570b7e0df57793d114007b5ee1`, qui contient le manifeste V177 et les tests de cohérence.
- Commit V178 `72eb431c1e09359c65052e73284430f4ba07ad50`, qui contient le manifeste V178 et les tests de validation multi-circuits.

La définition documentée V177 :
- fenêtre centrée d'environ 1,0 s autour de chaque intervalle car_data ;
- fenêtre acceptée si durée 0,75–1,25 s et aucun trou interne supérieur à 0,75 s ;
- frein actif si au moins 50 % des échantillons de la fenêtre ont brake > 0 ;
- valeurs positives de décélération dans ces fenêtres frein-actives séparées au 75e percentile global des 18 tours : 22,2222 m/s² ; quartile supérieur = freinage fort, reste des décélérations positives = freinage moyen.

V178 conserve cette définition et ce seuil sans réoptimisation sur les circuits ajoutés. Les manifests décrivent une « décélération lissée » / « fenêtre centrée », mais ne spécifient pas la formule numérique exacte de dérivation ou de lissage (différence finie, gradient, régression locale, filtre, pondération ou gestion des bords).

Le commit V177 retrouvé ne contient pas le générateur historique, seulement manifeste, agrégats, tests et workflow. Les recherches de commits V177/V178 et les audits antérieurs indiquent que le générateur source n'a pas été retrouvé dans les branches/PR fusionnées. Donc l'OLS local actuel n'est pas démontré identique à V177/V178.

Point important de cohérence : 22,2222 m/s² est documenté comme percentile 75 calculé sur l'échantillon V177, pas comme une borne physique arbitrairement choisie. Le seuil reste inchangé. Pour reproduire les volumes historiques, il faut retrouver la série de décélérations lissées et son allocation d'intervalles, pas retoucher le seuil.

## 3. État de validation
- Aucun seuil modifié.
- Aucun coefficient, score pilote, règle sportive ou système pneus/trafic modifié.
- La projection séquentielle n'est pas encore implémentée/validée sur les 18 tours.
- La formule exacte de dérivation V177/V178 reste non documentée dans les artefacts historiques retrouvés.
- Les volumes GPS synchronisés précédents (17/18 tours) restent exploratoires et ne valident pas la performance freinage.
- Ne pas commencer la maîtrise freinage avant validation formelle de la performance freinage.

## Sources internes
- Commit V177 : https://github.com/arnorafter/jeu-f1/commit/8a8727cb7e12b570b7e0df57793d114007b5ee1
- Commit V178 : https://github.com/arnorafter/jeu-f1/commit/72eb431c1e09359c65052e73284430f4ba07ad50
- Commit ambiguïté de spécification : https://github.com/arnorafter/jeu-f1/commit/b101a3505a702884b0b5f2d061a26954854dad1d
