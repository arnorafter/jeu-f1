# V344 — passerelle de recherche des pneus pluie et intermédiaires

V344 réactive en mode recherche le prototype V46 retrouvé dans l'archive historique `F1_Race_Physics_V57_research_package.zip`, fichier `F1_V52_work/f1_wet_weather_tyre_v46.py`.

## Ce que la livraison apporte
- Modèle d'accumulation et de séchage de l'eau sur la piste.
- Classement exploratoire des cinq composés : Soft, Medium, Hard, Intermediate et Wet.
- Sensibilité exploratoire à la température et au drainage.
- Scénarios tour par tour : le calendrier d'intensité de pluie fourni par le scénario est prioritaire ; le drapeau pluie V292 est conservé séparément comme diagnostic. Le séchage du vent est explicitement fourni.
- Comparaison côte à côte entre la recommandation issue du prototype V46 et les fenêtres d'humidité V255 déjà approuvées, avec un taux d'alignement indicatif par tour. Ce taux est un diagnostic de divergence entre deux couches, pas une mesure de précision physique.
- Détection des changements de composé candidat.

## Statut essentiel
Tous les coefficients V46 sont des paramètres de recherche exploratoires. Le code historique le déclare explicitement : ils ne sont ni calibrés sur les chronos de course, ni validés comme règles de jeu. V344 les conserve à l'identique pour les tester, sans les figer ni les injecter dans V40/V91/V101.

Les fenêtres V255 restent inchangées : sec 0–20, intermédiaire 30–60, pluie 70–100. Les mesures d'eau du prototype V46 et les fenêtres V255 sont affichées séparément : leur concordance doit être étudiée, pas présumée.

Aucun delta chrono n'est utilisé pour décider une stratégie. Aucun arrêt au stand n'est généré. La température optimale propre à chaque composé n'est pas encore définie dans le modèle V46 et n'est donc pas inventée ici.

## Matrice saisonnière

V344 fournit aussi une matrice de scénarios pour les 18 GP officiels. Chaque GP reçoit une graine déterministe, une intensité de pluie explicite et un drainage de circuit explicite (0,5 par défaut, valeur héritée du prototype V46 et toujours exploratoire). La matrice de tests utilise 12 tours par GP comme scénario de validation logiciel ; elle ne prétend pas simuler les distances officielles ni une saison de course complète.

## Exécution
`python -m unittest V344.test_wet_weather_research_v344 -v`

## Garde-fous
Aucun paramètre sportif gelé, résultat historique, réglage, chrono, classement, inventaire de pneus ou code de production V40/V91 n'est modifié.


## Extension V345
La matrice contrôlée V345 complète cette passerelle avec quatre profils (averse brève, pluie persistante, forte pluie, piste en séchage) sur les 18 GP, soit 72 cas déterministes de recherche. Sa suite de tests est rattachée au même workflow CI.
