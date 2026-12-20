# V113 — écran de configuration d'une nouvelle partie

Ajoute un écran accessible sur `/new-game`, avec saisie du nom de saison, choix de l'une des six écuries et calendrier des 18 manches validées. Le brouillon est sauvegardé localement dans le navigateur et restauré à la réouverture.

**Périmètre honnête :** V113 livre l'écran et la persistance locale du brouillon. Il ne lance pas encore la simulation. La conversion en `GrandPrixPlanV103` exige les 18 fiches pilotes/voitures, les configurations de course, les stratégies pneus et les plans Safety Car complets. Ces données ne sont pas inventées ni remplacées par des valeurs par défaut. Le prochain chantier raccordera le brouillon à un constructeur de plans GP puis à V110/V103.

Aucune règle sportive, aucun coefficient et aucune donnée historique ne sont modifiés.

Tests : `python -m pytest -q V111/test_f1_web_service_v111.py`.
