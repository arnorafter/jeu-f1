# V112 — validation stricte de l'API du tableau de bord

Cette livraison additive durcit les contrôles d'entrée du service V111. Les payloads non finis ou mal structurés sont refusés avant exposition à l'interface : totaux NaN/Infinity, temps de course invalides, lignes de classification non objet et listes Safety Car incorrectes.

Aucune règle sportive, aucun coefficient et aucune donnée de calendrier ne sont modifiés.

Tests : `python -m pytest -q V111/test_f1_web_service_v111.py`.
