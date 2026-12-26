# V212 — noyau cinématique du tour de formation

## Livré
- Simulation discrète sur une longueur de circuit fournie explicitement.
- 18 voitures identifiées, ordre de grille immuable.
- 17 écarts entre voitures fournis explicitement ; le noyau interdit tout dépassement en limitant la progression du poursuivant à celle du précédent moins l'écart fourni.
- Vitesses par voiture fournies comme échantillons externes ; le dernier échantillon est maintenu si la séquence est épuisée.
- Temps de franchissement de la ligne calculé par interpolation dans le pas de temps.
- Garde-fou de durée maximale, validations strictes et résultat immuable.
- Contrôle géométrique : la somme des 17 espacements doit rester strictement inférieure à la longueur du circuit, afin que chaque ligne d'arrivée individuelle soit atteignable.

## Limites importantes
V212 est un noyau cinématique exécutable avec des entrées explicites. Il ne prétend pas encore être raccordé à la boucle historique V86/V91/V103 : aucune donnée de vitesse, distance de circuit, espacement ou état de véhicule n'est fabriquée pour simuler cette jonction. Le raccordement moteur doit fournir ces entrées depuis le modèle de course et récupérer l'état de fin de formation avant le départ V210.

Aucune vitesse de formation, aucun écart de grille, aucune consommation carburant/pneu, aucun réglage moteur et aucune règle sportive par défaut ne sont ajoutés. V210, V211, V95 et les moteurs historiques restent inchangés.

## Tests
`python -m unittest -v test_f1_formation_lap_kinematics_v212.py`
