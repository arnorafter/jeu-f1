# V111 — service web de l'application F1

V111 ajoute un serveur Python standard-library qui sert la PWA et expose les
données validées du moteur de nouvelle partie.

## Routes publiques

- GET / et GET /new-game : interfaces PWA et configuration de nouvelle partie.
- GET /api/health : état de santé du service.
- GET /api/season : dernier export de championnat validé.
- GET /api/new-game/roster : roster officiel des 18 pilotes et 6 écuries.
- GET /api/new-game/circuits : 18 profils géométriques simplifiés, non assimilés
  à des distances de course.
- GET /api/new-game/car-potential : potentiel statique moteur/châssis V120.
- GET /api/new-game/readiness : audit V302 de préparation au lancement, superposé à V118 ; distingue les chronos neutres disponibles du rythme pilote non calibré et conserve le verrou fail-closed tant qu'aucune politique de production incidents/Safety Car n'est approuvée.
- GET /api/new-game/race-reference : références OpenF1 2024, 16/18 GP du jeu.
- GET /api/new-game/legacy-reference : résultats de qualification Hockenheim
  2019 et Nürburgring 2020, plus les deux vues Monaco 2024 conservées hors
  calendrier. Les archives allemandes n'ont ni secteurs ni télémétrie continue ;
  les deux vues Monaco ne sont pas des sources indépendantes.
- POST /api/new-game/validate : valide la configuration de saison et le roster.
- POST /api/new-game/validate-engine-inputs : vérifie les entrées complètes
  nécessaires à la construction des 18 plans, sans lancer la simulation.
- POST /api/new-game/validate-dynamic-season-inputs : vérifie les 18 plans
  V117 pour le pont V128/V127, refuse les Safety Cars préprogrammées et
  confirme que les politiques dynamiques restent à injecter ; aucune course
  n'est lancée.
- POST /api/new-game/run-season : lance les 18 GP uniquement si le verrou V118
  confirme que toutes les entrées obligatoires sont disponibles ; refuse
  également d'écraser un championnat déjà publié.

## Gouvernance des données

Les références OpenF1 et les références historiques complémentaires sont
strictement descriptives et en lecture seule. Elles ne changent aucune note,
aucun coefficient, aucune règle sportive, aucune probabilité de Safety Car
et aucun paramètre physique. Monaco reste hors du calendrier approuvé de
18 GP. Hockenheim 2019 et Nürburgring 2020 restent des chronos de qualification
uniquement.

## Déploiement et stockage

Render fournit automatiquement PORT. Le fichier render.yaml décrit le
déploiement Python à partir de la racine du dépôt. Le fichier de championnat
est déterminé par F1_SEASON_FILE, par défaut V111/data/season.json. Le stockage
local du service Render est éphémère sans disque persistant configuré ; cette
version ne prétend donc pas assurer la conservation durable des parties.

## Tests

python -m pytest -q V111/test_f1_web_service_v111.py


## Garde d'entrée du lancement de saison

`POST /api/new-game/run-season` exige maintenant un objet JSON avant d'interroger le contrôle global de disponibilité. Les tableaux, chaînes et valeurs nulles sont refusés en HTTP 400 (`invalid_new_game_input`) ; aucune vérification de disponibilité ni écriture de saison n'est déclenchée. Cette garde complète la validation d'objet déjà présente dans V119 et ne modifie aucun paramètre sportif.

Test associé : `test_run_season_rejects_non_object_payload_before_readiness_check` dans `V111/test_f1_web_service_v111.py`.


## Manifeste V264 — stratégies pneus complètes V285/V286/V287

L'endpoint `GET /api/new-game/input-manifest` reflète désormais le raccordement des 54 stratégies joueur (V285) et des 270 stratégies adverses (V287), assemblées dans les 18 plans via V286 et validées par V284/V94. Les 36 occurrences `starting_compound` / `pit_plans` ne sont donc plus comptées comme dépendances absentes. Le manifeste expose `resolved_strategy_field_instances=36`. Les températures d'air et de piste sont alimentées automatiquement par la météo procédurale V292/V293 : elles ne constituent pas des blocages. Les 18 pertes de temps de voie des stands sont désormais calculées par circuit via V320, hors immobilisation pour changement des pneus. Le manifeste compte **0 occurrence non résolue** pour ce contrat d'entrée ; cela ne signifie pas que le verrou global V118 est ouvert, ni que le lancement de saison est prêt. `POST /api/new-game/validate-engine-inputs` reste un contrôle préalable sans simulation ; `run-season` reste soumis à la readiness globale.


## Endpoint V321 — lancement d'un championnat météo pluvieuse

POST /api/new-game/run-rain-season accepte un payload de course complet compatible V119, ainsi qu'une intensité de pluie explicite (0 à 1) et rain_override (null/true/false). Il passe d'abord par le contrôle V118. Si ready_for_simulation est faux, la réponse est HTTP 423 et aucune publication n'est effectuée. Si le verrou est ouvert, V321 appelle la préparation V119, le moteur pluvieux V295 et le dashboard V296. Le parcours standard run-season reste inchangé.

La route réutilise le fournisseur pneus IA et l'ajusteur V289 lorsqu'ils sont présents. Les fixtures de tests ne constituent pas une configuration de production. L'interface n'affiche pas encore de bouton de lancement : elle reste en mode configuration tant que le verrou V118 n'est pas ouvert.


## V317 — lancement standard raccordé à la météo procédurale

Après ouverture du verrou V118, `POST /api/new-game/run-season` passe désormais par `launch_season_v293` au lieu d'appeler directement V119. Les températures manquantes sont générées par V292 à partir des graines V273 et intégrées aux plans V117 ; les valeurs explicites du joueur restent prioritaires. Le tableau de saison conserve le rapport complet de provenance et les timelines météo. Le parcours pluvieux V321 reste distinct et inchangé. Le mode standard V293 reste sec uniquement : aucune physique pluie n'est revendiquée.

Le test HTTP `test_run_season_endpoint_executes_only_after_readiness_gate_opens` vérifie maintenant le rapport V293/V292 et les 18 timelines générées. Le verrou V118 reste obligatoire avant tout lancement.


## V318 — météo procédurale non bloquante

La météo historique réelle n'est pas une dépendance du jeu et aucune archive météo externe n'est requise. Le lancement standard génère les températures manquantes de manière déterministe via V292/V293 à partir des graines V273 et des profils climatiques du jeu. Les seules occurrences encore non résolues dans le manifeste V264 sont les 18 pertes de temps de voie des stands ; elles sont indépendantes de la météo et restent distinctes du temps d'immobilisation pour changement de pneus.
