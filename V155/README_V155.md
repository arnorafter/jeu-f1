# V155 — résolution géométrique des duels

V155 complète le détecteur V92 en vérifiant l'ordre de franchissement à l'entrée ET à la sortie d'une fenêtre.

- Un dépassement n'est déclaré que si la voiture qui était derrière à l'entrée franchit la sortie avant la voiture qui était devant.
- Si l'ordre ne s'inverse pas, le résultat est « DEFENDED », jamais un dépassement.
- Si l'écart d'entrée dépasse le seuil de la fenêtre ou si la télémétrie de sortie manque, aucun duel n'est déclaré.\n- Les franchissements sont aussi filtrés sur l'intervalle maximal entre échantillons, la vitesse minimale et l'erreur latérale maximale de projection.
- Une voiture ne participe qu'à un duel par tour dans cette version.
- Les notes d'attaque et de défense sont conservées comme contexte d'analyse ; elles ne forcent pas une permutation et ne changent aucun coefficient gelé.
- La provenance est explicite : SIMULATION_GENERATED par défaut ; REAL_SYNCHRONIZED_TELEMETRY uniquement pour de vraies traces synchronisées.

Limite : ce module résout les événements géométriques à partir de traces fournies. Il ne génère pas encore les traces intra-tour depuis V86. Il ne transforme donc pas artificiellement les classements fin de tour en GPS. Le raccordement au producteur de positions V86 et la calibration sur données de course restent les étapes suivantes.

Tests : python -m unittest discover -s V155 -p test_*.py -v
