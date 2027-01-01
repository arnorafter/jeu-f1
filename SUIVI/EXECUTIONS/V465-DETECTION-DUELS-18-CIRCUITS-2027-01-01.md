# V465 — détection live de présence d'un duel sur les 18 circuits

Date : 1 janvier 2027  
Branche : `feature/v453-live-session-wheel-audit-contract`  
Commit d'intégration V261 : `1013530ba3b26114b38532386430d90c4e69e467`

## Travail réalisé

- Réutilisation du catalogue V92 `V92/V92_pass_windows_18.csv` : une fenêtre active pour chacun des 18 GP.
- Adaptation des noms officiels du calendrier vers les libellés V92 pour Australia/Australie et Brazil/Brésil.
- Nouveau module V465 : snapshots runtime V158, flux V157 et détection de proximité V92.
- Raccordement automatique à la session live V261 ; les événements sont dédupliqués par tour, fenêtre et paire.
- Publication d'un flash `OVERTAKE_OPPORTUNITY` et exposition de l'historique récent dans l'état live.
- Le signal indique uniquement qu'un duel est présent. Il ne décide pas du succès/échec du dépassement et ne modifie pas le calculateur de réussite existant.
- Le flash informatif ne libère pas l'attente de décision du joueur.
- Optimisation : aucun scan avant le franchissement de la fenêtre ; un tour est arrêté de rescanner lorsque toutes les voitures qui y sont entrées ont franchi la fenêtre. Les scans sont indexés par tour.

## Tests confirmés

- GitHub Actions V465 [run 53210930639](https://github.com/arnorafter/jeu-f1/actions/runs/53210930639) : **success**.
- Pytest V465 : **8 passed in 0.08s**.
- Les tests couvrent les 18 fenêtres, la détection d'une paire proche, l'absence de faux duel hors seuil, la déduplication, les alias du calendrier et l'arrêt des scans après passage du peloton.

## Intégration live — en attente au moment de ce relevé

- V460 live session [run 53210995846](https://github.com/arnorafter/jeu-f1/actions/runs/53210995846) : queued/in progress.
- V373 live race integration [run 53210995816](https://github.com/arnorafter/jeu-f1/actions/runs/53210995816) : queued/in progress.
- V86 full regression [run 53210995864](https://github.com/arnorafter/jeu-f1/actions/runs/53210995864) : in progress.
- Les runs antérieurs sur le commit V261 précédent ont échoué sur deux délais de tests live (V460 run 53210578986 et V373 run 53210579063). Le scan V465 a ensuite été optimisé ; ces échecs restent conservés dans l'historique et ne sont pas déclarés verts. Les nouveaux runs ci-dessus doivent confirmer la correction.

## Périmètre préservé

Aucun paramètre sportif, calcul de réussite de dépassement, dimension de voiture, largeur de piste, règle de pneus, règle Safety Car ou pénalité n'a été modifié. Aucun merge dans `main`, aucun déploiement, aucune dépense ni activation de facturation. Aucun pourcentage global n'est augmenté sur la seule base des tests V465.


## Complément d'intégration live — 1 janvier 2027

- GitHub Actions V460 [run 53210995846](https://github.com/arnorafter/jeu-f1/actions/runs/53210995846) : **success**.
- Tests V460 : **28 passed, 2 subtests passed in 21.31s**. Les deux tests de session live qui expiraient avant l'optimisation passent maintenant.
- V373 live integration [run 53210995816](https://github.com/arnorafter/jeu-f1/actions/runs/53210995816) : encore en cours.
- V86 full regression [run 53210995864](https://github.com/arnorafter/jeu-f1/actions/runs/53210995864) : encore en cours.
- La validation V465 (8 tests) et V460 (28 tests + 2 sous-tests) est confirmée. La validation globale reste en attente des runs V373 et V86.


## Complément V373 — intégration réelle 18 voitures validée

- GitHub Actions V373 [run 53210995816](https://github.com/arnorafter/jeu-f1/actions/runs/53210995816) : **success**.
- Tests V454 geometry adapter, V455 vehicle dimension intake, V458 timestamped duel feed, V373 incident/race-control/penalty tests, real 18-car live race integration and HTTP/API regression : all steps successful.
- Le nouveau détecteur V465 est donc compatible avec le parcours live V261 et les tests d'incidents/race-control V373.
- Seule la régression générale V86 [run 53210995864](https://github.com/arnorafter/jeu-f1/actions/runs/53210995864) reste en cours au moment de ce relevé.


## Validation générale finale — 1 janvier 2027

- GitHub Actions V86 [run 53210995864](https://github.com/arnorafter/jeu-f1/actions/runs/53210995864) : **success**. Régression moteur/Safety Car/V92/V93, audit d'identité V342, simulation complète V332 des 18 GP avec toutes les équipes, réconciliation du championnat et audit GPS V198 : tous les steps réussis.
- GitHub Actions V295/V296 [run 53210995850](https://github.com/arnorafter/jeu-f1/actions/runs/53210995850) : **success**, intégration pluie pleine saison et publication du dashboard.
- Chaîne de validation du raccordement V465 : V465 8 tests passés ; V460 28 tests + 2 sous-tests passés ; V373 course réelle à 18 voitures et API/HTTP passés ; V86 full regression et V295/V296 également verts.
- Les échecs précédents du premier raccordement sont conservés dans l'historique ; les validations finales portent sur le code optimisé et le commit d'intégration V261.
- Aucun merge dans `main`, aucun déploiement, aucune dépense ni activation de facturation. Avancement global maintenu à 87 % : cette livraison clôt la détection live de duel sur les 18 circuits, mais ne justifie pas à elle seule de déclarer l'ensemble du jeu terminé.
