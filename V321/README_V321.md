# V321 — registre intégré des données six caractéristiques

V321 raccorde le registre géométrique complet V320 aux résultats exploratoires V183, sans confondre les deux sources.

- Calendrier : 18 GP, six familles, 108 cellules géométriques.
- Résultats télémétriques exploratoires V183 : nine circuits, six valeurs strictes et six valeurs larges par circuit.
- Les 54 cellules V183 présentes sont signalées comme exploratoires, jamais comme mesures de production.
- Les 54 cellules restantes ne sont ni extrapolées ni remplies.
- Les champs de distance mesurée de production restent vides sur les 108 cellules.
- Aucun temps pilote, coefficient V4, note ou règle du jeu n'est modifié.

Les deux définitions d'accélération restent côte à côte : V177 strict et V178 large. Les résultats V183 ne reproduisent pas encore les volumes V178 sur les circuits communs ; ils ne sont donc pas promus en données moteur.

Validation : `python -m unittest V321/test_integrated_18_gp_v183_diagnostics_v321.py -v`.
