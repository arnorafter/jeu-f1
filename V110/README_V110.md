# V110 — exécution et publication en un seul appel

V110 ajoute le point d'entrée applicatif qui manquait après V109 :

`run_and_publish_season_v110(rounds, destination)`

1. reçoit les plans GP effectivement configurés par l'application ;
2. exécute la saison avec le moteur V103 et ses contrôles ;
3. n'exporte les résultats qu'après réussite complète de la saison ;
4. utilise V109 pour publier le JSON consommé par l'interface.

La fonction ne crée aucun plan de course et n'invente aucune valeur de réglage,
stratégie, météo ou événement. Si le précontrôle ou la simulation échoue,
l'export précédent n'est pas touché.

V110 constitue le point d'entrée pour le futur service web. Il ne prétend pas
être lui-même un serveur ni une synchronisation hébergée.

Tests : `python -m pytest -q V110/test_f1_season_runner_v110.py`.
