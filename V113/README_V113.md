# V113 — écran de configuration d'une nouvelle partie

Ajoute un écran accessible sur `/new-game`, avec saisie du nom de saison, choix de l'une des six écuries et calendrier des 18 manches validées. Le brouillon est sauvegardé localement dans le navigateur et restauré à la réouverture.

**Périmètre honnête :** V113 livre l'écran et la persistance locale du brouillon. Il ne lance pas encore la simulation. La conversion en `GrandPrixPlanV103` exige les 18 fiches pilotes/voitures, les configurations de course, les stratégies pneus et les plans Safety Car complets. Ces données ne sont pas inventées ni remplacées par des valeurs par défaut. Le prochain chantier raccordera le brouillon à un constructeur de plans GP puis à V110/V103.

Aucune règle sportive, aucun coefficient et aucune donnée historique ne sont modifiés.

Tests : `python -m pytest -q V111/test_f1_web_service_v111.py`.


## Correctif d'affichage — 20 décembre 2026

L'écran n'affiche maintenant qu'un seul panneau de potentiel statique V120 par écurie et par GP. Le panneau redondant et son ancien chargeur API ont été retirés ; le rendu existant conserve les 18 valeurs et reste en lecture seule. Le test de route V111 vérifie l'unicité du panneau et de l'appel API. Aucun calcul, coefficient, calendrier ou paramètre sportif n'est modifié.



## Raccordement du chemin Safety Car dynamique — V128

Le backend dispose maintenant d'un précontrôle V128 qui prend les 18 plans
complets V117, refuse tout événement Safety Car préprogrammé et prépare le
raccordement au contexte physique V127. La route
`POST /api/new-game/validate-dynamic-season-inputs` valide les entrées sans
lancer la simulation ; elle indique explicitement que la source d'incidents
et la politique Safety Car de production doivent encore être fournies.

L'écran ne demande volontairement pas de saisir à la main des chronos,
carburants, distances ou stratégies qui n'ont pas de source approuvée. Le
panneau de préparation V118 affiche maintenant également l'absence de politique
d'incidents de production. Aucun bouton de lancement ne sera activé sur la base
de valeurs inventées ou d'événements historiques.


## Persistance étendue des choix de préparation — 28 décembre 2026

Le brouillon local V113 passe au schéma 2 et conserve, en plus du nom, de l'écurie et du calendrier, le Grand Prix sélectionné pour les réglages, les trois programmes d'essais libres et les quatre valeurs d'humidité saisies pour l'analyse des fenêtres de pneus. À la réouverture, les sélections ne sont restaurées que si elles correspondent aux options de l'interface ; les humidités sont restaurées uniquement si elles sont des entiers compris entre 0 et 100. Les brouillons historiques de schéma 1 restent lisibles. Cette persistance ne transforme pas les analyses en réglages de course et ne lève aucun blocage V117.

Test HTTP statique ajouté à `V111/test_f1_web_service_v111.py` : `test_new_game_page_persists_setup_and_practice_draft_inputs`.


## Garde-fou brouillon local V113 — 28 décembre 2026

Le chargement du brouillon V113 ignore et supprime désormais aussi les valeurs JSON valides mais de forme incorrecte (tableau, chaîne, nombre ou booléen), au lieu de les laisser stockées sans restauration. Les objets valides restent compatibles avec le schéma historique v1 et le schéma courant v2 ; les champs étendus continuent d'être restaurés uniquement après validation de leur type et de leur domaine. Test HTTP statique V111 ajouté pour verrouiller le garde-fou. Aucun paramètre sportif, chrono, réglage moteur ou calendrier modifié.
