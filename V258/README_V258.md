# V258 — interactions en direct pendant le Grand Prix

V258 définit les contrats d'interaction du joueur après le départ :
- un flash à la fois, uniquement lorsqu'un événement observé le justifie ; un tour calme ne déclenche rien ;
- bouton radio ingénieur pour demander des informations sur les rivaux, la météo, les pneus, la stratégie ou le moment d'arrêt ;
- arrêt au stand manuel uniquement lorsque le repère de la zone d'arrêt est visible ;
- bouton de relance verrouillé jusqu'à la fin du service et au signal explicite du mécanicien ;
- coupe caméra immersive embarquée ou caméra TV lors d'une tentative de dépassement/défense, et caméra dédiée à l'entrée, l'arrêt et la sortie des stands.

## Limites assumées
Ce module est une première brique testée de l'interface et de la machine d'état. Il ne prétend pas encore être raccordé au moteur de simulation V101/V103 ni à une interface de course en direct. Les signaux doivent venir du moteur, jamais être inventés par l'écran. Il n'ajoute aucun seuil de dépassement, aucune probabilité d'incident, aucune seconde de performance et aucun coefficient de pneus. Les informations ingénieur ne peuvent exposer que des faits déjà observés ; elles ne prédisent pas la météo future et ne donnent jamais accès aux optima cachés.

## Tests
`python -m pytest -q V258/test_live_grand_prix_interaction_v258.py`
