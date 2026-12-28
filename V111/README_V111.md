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
- GET /api/new-game/readiness : audit V118 de préparation au lancement.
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

L'endpoint `GET /api/new-game/input-manifest` reflète désormais le raccordement des 54 stratégies joueur (V285) et des 270 stratégies adverses (V287), assemblées dans les 18 plans via V286 et validées par V284/V94. Les 36 occurrences `starting_compound` / `pit_plans` ne sont donc plus comptées comme dépendances absentes. Le manifeste expose `resolved_strategy_field_instances=36` et **54 occurrences restantes** : températures d'air, températures de piste et perte pit lane, 18 GP chacune. `POST /api/new-game/validate-engine-inputs` reste un contrôle préalable sans simulation ; `run-season` reste soumis à la readiness globale.


## V293 — correction du manifeste météo

Le précédent addendum décrivait encore les températures comme deux dépendances externes par GP. V293 génère maintenant une paire de températures déterministe à partir du nom de saison et du profil climatique de conception de chaque circuit. Il s'agit de valeurs de jeu reproductibles, pas de relevés météorologiques historiques. Le manifeste V264 classe donc les 36 champs météo comme disponibles ; **18 champs pit lane** restent bloquants. Le verrou de lancement demeure fermé tant que la source pit lane et les autres prérequis sont incomplets.


## V294 — collecte pit lane multi-saison

V294 étend la collecte OpenF1 à 2024–2026 pour agréger les durées de voie et durées stationnaires disponibles. Le champ reste bloquant tant que des observations complètes ne sont pas obtenues pour chacun des 18 GP. Les rapports FIA historiques de Hockenheim 2019 et Nürburgring 2020 donnent des durées totales, sans durée stationnaire séparée ; ils ne sont pas injectés bruts.
