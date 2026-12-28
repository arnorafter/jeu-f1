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
