# V457 — exécution physique de la reprise Safety Car en trois tours

V457 raccorde la décision V456 au moteur V101 via V127.

- Une décision V127 avec `restart_laps=3` déclenche une seule extension de course de trois tours.
- Les tours supplémentaires repassent dans la boucle physique V101 : les 18 voitures conservent leurs objets d'état, pneus, carburant, moteur, usure et chronos.
- Les trois tours supplémentaires sont simulés comme des tours de course normale (Safety Car inactive).
- V456 verrouille la reprise : une nouvelle demande Safety Car pendant ces trois tours est ignorée et ne prolonge pas la course.
- Aucun seuil d'incident ou déclencheur Safety Car n'est inventé ; le callback fourni par l'appelant reste maître du déclenchement.

Le tour de l'intervention Safety Car est d'abord simulé sous Safety Car, puis les trois tours de reprise sont ajoutés. Le modèle ne simule pas encore une durée chronométrée d'immobilisation sous drapeau rouge : aucun temps d'arrêt n'est ajouté au classement.

Validation CI : les dépendances physiques historiques sont restaurées depuis l'archive V57 déjà versionnée dans le dépôt. La suite exécute 32 tests : V455 (6), V456 (6), V101 (5), V127 (13) et V457 (3), puis compile les couches intégrées. Les tests V457 exécutent les 18 voitures sur la distance complète et vérifient les trois cas limites d'une course de 60 tours : intervention au tour 58 (arrivée 61), 59 (arrivée 62) et 60 (arrivée 63). Un second incident est injecté pendant la reprise et ne déclenche pas une nouvelle Safety Car. Le drapeau rouge ne reçoit toujours pas de durée d'immobilisation chronométrée.


## V477 — couverture du Safety Car antérieur

Un test d'intégration supplémentaire exécute une Safety Car normale au tour 12, puis une nouvelle intervention au tour 59 d'une course de 60 tours. Il vérifie que l'intervention antérieure ne bloque pas le drapeau rouge, que la reprise ajoute exactement trois tours et qu'une nouvelle demande au tour 60 est ignorée pendant la reprise. Les 18 voitures terminent au tour 62, avec uniquement les tours 12 et 59 neutralisés.


## V481 — couverture de la frontière du dernier tour dans V261

Le test d'intégration live V261 couvre maintenant explicitement une course de 60 tours avec une Safety Car antérieure au tour 12 puis une intervention au tour 60. Il vérifie le drapeau rouge au tour 60, l'extension unique de la distance à 63 tours et le décompte des trois tours de reprise (61, 62 et 63). Cette couverture complète le test physique V457 des cas 58/59/60 et le test V477 de non-blocage par une Safety Car antérieure. Le test ne change aucune règle ni aucun paramètre sportif.



## V483 — décompte CI exact après durcissement V455

Le workflow V457 exécuté sur le commit `cf5dc03ed8cccd76e9373f2a20e3b0667416dc03` confirme : V455 (7 tests), V456 (6), V101 (6), V127 (13), V457 (3), puis V261 live (27). Cela représente 35 tests dans les couches Safety Car/physique et 27 tests live, suivis de la compilation intégrée réussie. Ce relevé corrige le décompte historique de 32 tests indiqué plus haut, sans supprimer ni réécrire cette note précédente.
