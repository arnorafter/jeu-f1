# V369 — audit de la Variante Bassa d'Imola

Date : 31/12/2026

## But
Qualifier la composante OSM distincte constituée des ways 176764793, 1025616646 et 1025616647, sans la confondre avec la boucle GP active.

## Constat historique documenté
- L'historique officiel de l'Autodromo indique que la Variante Bassa a été construite en 1972 pour ralentir les voitures sur la ligne droite des stands.
- Le même historique indique qu'une **Nuova Variante Bassa** a été réalisée en 2009 pour neutraliser le léger virage à droite utilisé par les voitures.
- La carte FIA 2024 est la référence du tracé GP actuel et donne 4,909 km.

Sources :
- https://www.autodromoimola.it/en/history/
- https://www.autodromoimola.it/tracciato/
- https://www.fia.com/sites/default/files/decision-document/2024%20Imola%20Event%20-%20Circuit%20Map%20Imola%202024.pdf

## Méthode V369
L'outil consomme l'audit relationnel V367, vérifie la présence des trois IDs dans les candidats raceway, contrôle qu'ils forment une composante séparée de la boucle principale, calcule les longueurs et l'emprise géographique, puis émet une classification prudente.

## Décision
**Composante alternative Variante Bassa, séparée du tour GP courant.** Elle est conservée en tant que variante distincte. La topologie seule ne permet pas de dater précisément la configuration représentée (ancienne variante, modification intermédiaire ou nouvelle variante). Aucun point n'est ajouté à V361 et aucune géométrie active n'est modifiée.

## Tests
`PYTHONPATH=V369 python -m unittest discover -s V369 -p 'test_*.py' -v`
