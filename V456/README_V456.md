# V456 — raccord V127 / V455 de la décision Safety Car

V456 fournit `SafetyCarPolicyBridgeV456`, un callable directement utilisable
comme argument `safety_car_policy` de `run_incident_driven_race_v127`.

- Le déclenchement de la Safety Car reste fourni par une fonction métier
  explicite `deployment_policy(context) -> bool`. V456 n'invente aucun seuil
  d'incident ni aucune probabilité.
- La décision de déploiement est passée à V455.
- Les décisions ordinaires restent inchangées.
- Dans les trois derniers tours, V455 émet l'instruction drapeau rouge puis
  reprise de trois tours.
- Chaque instruction est conservée dans `bridge.records`, en plus du booléen
  consommé par V127.

## Limite d'intégration explicite

V101/V127 ne consomment actuellement qu'un booléen Safety Car par tour et
simulent une distance de course fixe. Ils ne savent pas arrêter la course sur
drapeau rouge, remettre les voitures en grille, ni ajouter trois tours à la
distance. V456 raccorde donc la décision et expose l'instruction de reprise,
mais ne prétend pas exécuter physiquement la reprise de trois tours. Ce dernier
raccord nécessite une extension du moteur de course, qui doit préserver les
états physiques des 18 voitures.

Tests : `python -m unittest discover -s V456 -p 'test_*.py' -v`.
