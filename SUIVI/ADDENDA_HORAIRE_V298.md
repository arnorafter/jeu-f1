# Addendum append-only — V298 — 28 décembre 2026

Branche de travail : `feature/v295-season-rain-integration` · PR #177 · base `feature/v294-rain-slick-physics`.

## Livraison : météo V292 visible pendant la course V261

- Nouveau module `V298/live_race_weather_v298.py` : adaptateur strict d'observation entre le générateur déterministe V292 et la session live.
- Au démarrage du GP, V261 crée une seule timeline météo avec le GP, la distance et la graine déjà présents dans le plan de course. Aucune source météo externe ni observation historique n'est sollicitée.
- À chaque fenêtre de décision, le snapshot expose uniquement la ligne du tour courant : état, précipitations, température air/piste, humidité, vent et humidité de piste.
- L'ingénieur de course répond désormais à la demande MÉTÉO avec ces données issues du snapshot. L'écran `V261/race.html` affiche un panneau météo mis à jour avec la course.
- Le premier tour est couvert avant que le classement dispose de données : le snapshot initial contient également la météo et la radio ingénieur peut la restituer.
- Les tests vérifient déterminisme, provenance, tour exact, absence de fuite de timeline future, validation de bornes de tour et raccord au vrai flux de session V261.

## Frontière physique conservée

V298 est volontairement une livraison d'observation et d'interface, pas une activation de la physique pluie. Le snapshot expose explicitement `physics_applied=false` et `wet_tyre_physics_enabled=false` ; V261 conserve `wet_race_enabled=false`. V101 demeure le moteur live, tandis que V294 adapte le moteur V91 et exige une intensité explicite. Aucun seuil d'humidité converti en intensité, coefficient ou comportement de pneus intermédiaires/pluie n'a été inventé. La course reste slick-only jusqu'à un raccord physique démontré et validé.

## CI

- Workflow V295/V296/V297/V298 + V261/V290/V111 [run 52351245350](https://github.com/arnorafter/jeu-f1/actions/runs/52351245350) : **success — 80 tests réussis et 10 sous-tests réussis en 39,88 s**.
- V294 physique slick/pluie [run 52351245421](https://github.com/arnorafter/jeu-f1/actions/runs/52351245421) : success.
- V284 stratégie pneus [run 52351245358](https://github.com/arnorafter/jeu-f1/actions/runs/52351245358) : success.
- V235 recommandations réglages [run 52351245435](https://github.com/arnorafter/jeu-f1/actions/runs/52351245435) : success.
- V236 essais libres [run 52351245258](https://github.com/arnorafter/jeu-f1/actions/runs/52351245258) : success.
- V290 collecte météo historique externe [run 52351245438](https://github.com/arnorafter/jeu-f1/actions/runs/52351245438) : failure, même limite déjà documentée de sessions externes indisponibles ; cette collecte ne participe pas à la météo jouable V292.
- Régression générale V86 [run 52351245433](https://github.com/arnorafter/jeu-f1/actions/runs/52351245433) : en cours à l'heure de cet addendum ; résultat non présumé.

## Historique et limites

- Commits V298 : `33de371` module, `2743a9c` tests, `5e635c9` documentation, `cf97994` raccord session, `6b2a2b3` couverture premier tour, `143bb2b` CI.
- Aucun ancien module, coefficient, règle, classement ou résultat n'a été écrasé. Aucun Q3 ajouté.
- Aucun déploiement, service externe, coût ou facturation.
- PR #177 demeure en brouillon et non fusionnée.
- Avancement global conservé à 76 % : V298 améliore le périmètre live mais ne clôt pas la tâche 54 ni les blocages readiness V118/V119 ; aucun delta global n'est revendiqué.

## Prochaine priorité technique

Réaliser le raccord physique V101/V294 sans changer les coefficients V40 : étudier un adaptateur additif qui transmet une intensité explicite par tour à V101, puis exiger une source d'intensité approuvée. Tant que l'intensité de pluie n'est pas spécifiée, garder le moteur fail-closed et ne pas assimiler `track_wetness` à `rain_intensity`.


## Complément CI — régression générale terminée

- V86 [run 52351245433](https://github.com/arnorafter/jeu-f1/actions/runs/52351245433) : **success — 570 tests réussis, 1 ignoré et 17 sous-tests réussis en 68,35 s**.
- La suite de dépendances complète confirme que le raccord météo live V298 ne régresse pas le moteur, le contrôle Safety Car, les réglages, les essais libres ni les interfaces existantes.
- La collecte historique OpenF1 V290 demeure la seule exécution en échec dans ce groupe, sur ses appels externes indisponibles ; le générateur local V292 et le test live V298 sont verts.


## Correction d'architecture V299 — 28 décembre 2026

Le pont V299 a démontré par tests que V101 peut recevoir la sous-classe `RainEnabledRaceConfigV294` sans modifier la boucle V101 : la validation polymorphique passe par le garde-fou V294 et la boucle V101 transmet déjà `rain_by_lap` à V40 à chaque tour. La limite n'est donc pas une incompatibilité de moteur. La véritable condition restante est la fourniture d'une intensité explicite approuvée ; aucune conversion de `track_wetness` n'est supposée. V298 reste une couche d'observation seule dans V261 tant que cette politique n'est pas approuvée.
