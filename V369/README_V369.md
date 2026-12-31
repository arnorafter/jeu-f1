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

## Résultat live confirmé — 31/12/2026

Workflow GitHub Actions [53004834792](https://github.com/arnorafter/jeu-f1/actions/runs/53004834792) : success. Les quatre tests de fixture, l'extraction Overpass live, la classification et la publication de l'artefact ont réussi.

Relation OSM 9291096, version 6 :
- way 176764793 : 114,26 m, 3 nœuds ;
- way 1025616646 : 34,11 m, 8 nœuds ;
- way 1025616647 : 20,50 m, 7 nœuds ;
- total des trois ways : **168,87 m** ;
- composante de 3 ways, séparée de la boucle GP principale ;
- emprise WGS84 : longitude 11.7163452 à 11.7181493 ; latitude 44.3437867 à 44.3440525.

Artefact : `v369-imola-variante-bassa-audit`, ID 18346955674, SHA-256 `7fcdfb5147e2a56e22c89e4c8fabae706d570ebf9a3fe76b8de9a3d1fafdffe6`.

Cette extraction confirme une composante cartographiée comme Variante Bassa, mais ne permet pas de l'attribuer à une année/configuration précise. La géométrie reste hors de la boucle GP actuelle. Aucun changement de V361.
