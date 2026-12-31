# V366 — audit de provenance des références OpenStreetMap d'Imola

Date : 31/12/2026
Base : main au commit 7743b896060739e9b52e06ad72f7c2657bff764c.

## Découverte vérifiée

La page RaceTrack Atlas consultée pour identifier une source géospatiale indépendante cite le way OSM 59374219 comme source de la carte du circuit. La page native OpenStreetMap identifie pourtant cet objet comme « Tribuna A », avec les tags building=grandstand et leisure=bleachers, et neuf nœuds. Ce way ne représente donc pas une ligne centrale de piste. Il ne doit pas être utilisé pour valider ou densifier Imola.

Autres objets contrôlés :
- Relation OSM 9291096 : nom de l'autodrome, type=circuit, version 6, 37 membres. Référence pertinente, mais les membres et leurs rôles n'ont pas encore été extraits et ordonnés pour reconstruire une ligne centrale.
- Way 196368195 : « Pit Lane », highway=raceway, 34 nœuds et membre de la relation en rôle pit_lane. Ce n'est pas la ligne centrale du tour.

## Conclusion

La recherche a identifié une erreur de sélection de source, pas une nouvelle géométrie indépendante exploitable. Le segment V361 de 427,28 m reste non certifié. Aucun point n'est interpolé, aucune coordonnée n'est changée et aucune règle/physique/chrono n'est touché.

V366 ajoute un audit de provenance qui rejette explicitement une tribune prise pour une piste et distingue une voie de pit-lane d'une relation circuit nécessitant l'extraction de ses membres. Il ne prétend pas résoudre la géométrie.

## Tests

    PYTHONPATH=V366 python -m unittest discover -s V366 -p 'test_*.py' -v

Cinq tests couvrent les objets grandstand, raceway, relation circuit et les erreurs de provenance.

## Sources consultées

- RaceTrack Atlas, page Imola : https://racetrackatlas.com/en/tracks/autodromo-imola/
- OSM way 59374219 (Tribuna A) : https://www.openstreetmap.org/way/59374219
- OSM relation 9291096 (Autodromo Internazionale Enzo e Dino Ferrari) : https://www.openstreetmap.org/relation/9291096
- OSM way 196368195 (Pit Lane) : https://www.openstreetmap.org/way/196368195
- Licence OpenStreetMap ODbL : https://www.openstreetmap.org/copyright

## Prochaine étape

Extraire l'historique courant de la relation 9291096, inspecter les 37 membres et leurs rôles, puis identifier uniquement les ways highway=raceway appartenant au parcours voiture. Vérifier la continuité, le sens et la configuration auto avant toute comparaison métrique avec V361.
