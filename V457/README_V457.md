# V457 — exécution physique de la reprise Safety Car en trois tours

V457 raccorde la décision V456 au moteur V101 via V127.

- Une décision V127 avec `restart_laps=3` déclenche une seule extension de course de trois tours.
- Les tours supplémentaires repassent dans la boucle physique V101 : les 18 voitures conservent leurs objets d'état, pneus, carburant, moteur, usure et chronos.
- Les trois tours supplémentaires sont simulés comme des tours de course normale (Safety Car inactive).
- V456 verrouille la reprise : une nouvelle demande Safety Car pendant ces trois tours est ignorée et ne prolonge pas la course.
- Aucun seuil d'incident ou déclencheur Safety Car n'est inventé ; le callback fourni par l'appelant reste maître du déclenchement.

Le tour de l'intervention Safety Car est d'abord simulé sous Safety Car, puis les trois tours de reprise sont ajoutés. Le modèle ne simule pas encore une durée chronométrée d'immobilisation sous drapeau rouge : aucun temps d'arrêt n'est ajouté au classement.

Validation CI : tests V455, V456, V101 et V127, puis compilation.
