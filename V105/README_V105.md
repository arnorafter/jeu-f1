# V105 — première interface graphique de saison

V105 livre une première interface autonome, responsive et utilisable sur téléphone
ou ordinateur. Elle consomme le contrat JSON V104.

## Écrans disponibles
- Tableau de bord saison (GP terminés, pilotes, écuries, tours Safety Car).
- Championnat pilotes.
- Championnat constructeurs.
- Calendrier et résultats par Grand Prix.
- Synthèse des événements Safety Car.

## Utilisation
Ouvrir `index.html` dans un navigateur puis importer un JSON exporté par V104.
L'interface n'invente aucune donnée : elle affiche un état vide tant qu'aucune
saison réelle n'est chargée. Les données importées sont contrôlées avant affichage
(version de schéma, 18 pilotes, 6 équipes, 18 voitures par GP et égalité des points).

Cette livraison est une première interface de consultation des résultats ; elle
ne constitue pas encore le jeu complet ni un moteur d'export automatique depuis
une partie en cours.

## Tests
`python -m unittest V105.test_f1_dashboard_interface_v105`
