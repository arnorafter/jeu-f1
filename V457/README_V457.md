# V457 — exécution physique de la reprise Safety Car en trois tours

V457 raccorde la décision V456 au moteur V101 via V127.

- Une décision V127 avec `restart_laps=3` déclenche une seule extension de course de trois tours.
- Les tours supplémentaires repassent dans la boucle physique V101 : les 18 voitures conservent leurs objets d'état, pneus, carburant, moteur, usure et chronos.
- Les trois tours supplémentaires sont simulés comme des tours de course normale (Safety Car inactive).
- V456 verrouille la reprise : une nouvelle demande Safety Car pendant ces trois tours est ignorée et ne prolonge pas la course.
- Aucun seuil d'incident ou déclencheur Safety Car n'est inventé ; le callback fourni par l'appelant reste maître du déclenchement.

Le tour de l'intervention Safety Car est d'abord simulé sous Safety Car, puis les trois tours de reprise sont ajoutés. Le modèle ne simule pas encore une durée chronométrée d'immobilisation sous drapeau rouge : aucun temps d'arrêt n'est ajouté au classement.

Validation CI actuelle : 6 tests V455 + 6 tests V456, tests V127 hérités, et compilation V101/V127/V456. Les tests de simulation V101 à 18 voitures ne sont pas exécutables dans ce dépôt isolé : ses modules physiques historiques importés (V40/V41/V50/V51) ne sont pas présents comme sources Python dans l'arbre Git. Le raccordement V101 est donc compilé, mais son exécution complète de bout en bout reste à valider dès que ces dépendances seront disponibles.
