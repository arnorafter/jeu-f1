# V119 — lancement protégé d'une saison explicitement configurée

V119 fournit le point d'entrée d'exécution qui manquait entre le constructeur V117 et le moteur V110/V103. Il reçoit un paquet complet d'entrées de course, construit et valide les 18 plans, lance la simulation, puis publie le tableau de bord de saison.

## Protections
- Exige les 18 pilotes et les 18 GP dans l'ordre officiel via V117.
- N'invente aucun chrono, carburant, nombre de tours, météo ou stratégie : le payload complet doit être fourni.
- Refuse de remplacer un fichier de saison déjà publié ; l'archivage doit être une action explicite séparée.
- Vérifie que l'export contient bien 18 GP avant de retourner un statut terminé.

Les fixtures synthétiques du test servent uniquement à vérifier l'exécution de bout en bout. Elles ne sont ni des valeurs par défaut, ni un jeu prêt à lancer depuis l'interface.

V119 expose l'API interne POST /api/new-game/run-season pour exécuter un paquet V117 complet. L'écran joueur n'affiche volontairement aucun champ JSON ni saisie technique : les plans doivent être générés automatiquement à partir de données approuvées avant d'activer le lancement depuis l'interface. V118 signale encore l'absence de calibrations de production (rythme, distance/tours, carburant et optima des réglages). Tant que ces sources ne sont pas raccordées, aucun lancement de championnat réel ne doit être proposé. Les fixtures synthétiques restent strictement réservées aux tests.

Tests : python -m pytest -q V119/test_f1_season_launcher_v119.py


## Raccord automatique des réglages joueur

Depuis le correctif additif V119, la présence de `player_setups_by_gp` active automatiquement le parcours V257 des cinq équipes adverses. Le drapeau historique `opponent_ai_enabled: true` reste accepté, mais n'est plus nécessaire lorsque les choix explicites du joueur sont présents. Les huit valeurs par pilote et les 18 GP restent validés par V257 ; aucun réglage n'est généré ou deviné.


## Vérification fail-closed des réglages incomplets

Le test V119 vérifie également qu'un payload qui contient `player_setups_by_gp` mais ne fournit pas les 18 jeux de réglages est rejeté par V257. Le lanceur ne retombe pas silencieusement sur le parcours standard et aucun tableau de saison n'est publié. Test : `test_present_but_incomplete_player_setup_payload_fails_closed`.


## V119 payload boundary guard

The launcher now rejects non-object payloads before inspecting the destination or calling the plan builder. This keeps the HTTP/JSON contract explicit and ensures malformed top-level inputs cannot create or modify a season artifact.

Regression coverage checks null, list and string payloads and confirms that no destination file is created. This does not add defaults or change any sporting rule.


## Complément interface — saisie explicite des réglages joueur

- V113 affiche désormais un éditeur compact par couple Grand Prix / pilote : le joueur choisit une manche et l'un des trois pilotes de son écurie, puis renseigne les huit paramètres officiels.
- Les 18 clés de Grand Prix suivent exactement `OFFICIAL_GPS` de V114. Les trois pilotes proviennent du roster serveur V53 ; aucune identité n'est déduite du libellé d'affichage.
- Les huit valeurs sont des entiers saisis explicitement entre 0 et 100. Les champs restent vides tant que le joueur ne les a pas renseignés ; aucune valeur neutre ou optimale n'est injectée.
- Les entrées partielles sont conservées dans `player_setup_draft` du brouillon local. Seules les fiches complètes sont sérialisées dans `player_setups_by_gp`, au format attendu par V257.
- Le compteur affiche le nombre de fiches complètes sur 54. V257 conserve son contrôle strict : tant que les 54 fiches ne contiennent pas chacune les huit valeurs, le raccord de saison échoue sans publication.
- Le bouton de sauvegarde existant inclut maintenant les deux structures dans le brouillon. Aucun lancement de saison n'est déclenché par cette sauvegarde.
- Test HTTP V111 : présence du panneau, des sélecteurs, du compteur, des huit clés et des 18 identifiants officiels vérifiés.
- Limite : la validation d'exécution de l'interface et de la suite globale reste soumise au workflow GitHub Actions. Aucun résultat CI n'est anticipé.



## Intégration de bout en bout des graines V273

Le lanceur V119 délègue à V117 la construction des 18 plans. Lorsque le payload fournit `season_name` mais omet les graines des manches, V117 les génère de façon déterministe via V273 et V119 peut poursuivre le lancement normal. Les graines explicitement fournies restent inchangées. Ce raccord ne remplit aucun autre champ obligatoire et ne contourne pas les contrôles du constructeur.

Le test d'intégration `test_launches_all_18_rounds_with_v273_generated_seeds` supprime les 18 graines du payload, fournit un nom de saison, appelle le vrai lanceur V119, puis vérifie la publication d'un tableau de championnat comprenant les 18 manches et leurs classements de 18 pilotes.


## Test d'intégration V273 + V257 sur le vrai lanceur V119

Un test supplémentaire exécute la chaîne complète avec les 18 graines omises et générées par V273 à partir du nom de saison, puis les choix explicites des trois pilotes de l'équipe humaine et les décisions des cinq équipes IA via V257. Le lanceur V119 publie les 18 GP et le test vérifie les 18 classements de 18 pilotes.

Ce test n'introduit aucune valeur par défaut de production : les réglages humains à 50 sont des données explicites du scénario de test uniquement. Les graines sont des métadonnées techniques déterministes. Les règles sportives et les paramètres gelés restent inchangés.


## V282 — carburant de course calculé avant le lancement

Le lanceur expose maintenant `prepare_season_plans_v119(payload)`, utilisé aussi par `POST /api/new-game/validate-engine-inputs`. Les charges initiales absentes sont calculées individuellement pour chaque pilote et chaque GP : consommation V40 en mode Performance, corrigée par la note `tactics` V51, puis deux tours de réserve sur le nombre de tours V272. Les charges explicitement fournies sont préservées.

Le marqueur de construction de 0,1 kg est ajouté uniquement à une copie mémoire du payload pour permettre le constructeur V117 strict ; il est remplacé avant tout appel à V110. Le payload original n'est pas modifié. Le test V119 vérifie également ce calcul avec les cinq équipes rivales V257, 18 pilotes et 18 GP.


## V285/V286 — raccordement préparé des stratégies pneus

- V113 permet au joueur de saisir les stratégies des trois pilotes pour chacun des 18 GP ; V285 valide les 54 fiches avec les distances V272 et les règles slick V94.
- V119 accepte maintenant le fournisseur de stratégies pneus en injection explicite via l'argument `opponent_tyre_strategy_provider`.
- Lorsque le payload contient `player_tyre_strategies_by_gp`, V119 exige le parcours V257 (réglages explicites joueur + décisions des cinq IA), puis transmet les plans préparés à V286.
- V286 applique les composés de départ et les arrêts explicites aux plans existants, sans reconstruire ni perdre les pénalités de réglages V253. V94 revalide chaque allocation.
- Le fournisseur IA est obligatoire et reçoit seulement le GP, l'écurie, ses trois pilotes, les tours de course V272 et une graine. Aucun tour d'arrêt ou composé n'est inventé.
- Le serveur web V111 n'a pas encore de fournisseur de production : un lancement HTTP avec des stratégies pneus échoue donc volontairement tant que cette politique n'est pas branchée. La vérification V285 des choix joueur reste indépendante et ne lance aucune course.


### Précision sur les plans d'arrêts existants
V117 exige déjà un plan slick sec valide pour construire ses plans de course. Quand un jeu complet `player_tyre_strategies_by_gp` et un fournisseur IA explicite sont ensuite présents, V119 autorise explicitement V286 à remplacer ces plans de préparation par les décisions complètes validées du joueur et des cinq IA. Sans ces deux entrées, aucune substitution n'a lieu ; V286 refuse par défaut les plans contenant déjà des arrêts.


## V297 — parcours de lancement météo pluvieuse

Le parcours V297 réutilise prepare_season_plans_v119 plutôt que de reconstruire les plans en parallèle. Le nouveau endpoint HTTP /api/new-game/run-rain-season est soumis au verrou de préparation V118 avant toute simulation. Il exige une intensité de pluie explicite et transmet les plans préparés au moteur V295 puis au dashboard V296.

Le parcours standard /api/new-game/run-season reste inchangé. Le parcours pluvieux conserve le fournisseur de stratégies adverses injecté par le service et l'ajusteur V289 fondé uniquement sur les résultats déjà terminés. V295 valide les mêmes limites d'ajustement V103 : seuls les composés slicks de départ et les plans d'arrêts peuvent changer.

Le raccord API ne signifie pas que le jeu est prêt à démarrer depuis l'écran. Tant que V118 ne déclare pas ready_for_simulation, le serveur répond HTTP 423 et ne démarre aucune simulation. Aucun bouton de lancement n'est exposé dans l'interface à ce stade.
