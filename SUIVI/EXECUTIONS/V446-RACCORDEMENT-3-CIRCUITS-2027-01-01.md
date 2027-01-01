# V446 — raccordement des duels continus à Abu Dhabi, Zandvoort et Imola

Date : 1 janvier 2027

## Raccordement
V446 fournit un point d'entrée commun de probes de duels à deux voitures sur les trois profils géométriques :
- Abu Dhabi : profil gameplay V442, corridor uniforme 12 m explicitement provisoire.
- Zandvoort : centreline géographique V406 chargée via l'adaptateur V415 ; largeur locale inconnue.
- Imola : profil gameplay V440, corridor uniforme 9 m explicitement provisoire.

Chaque probe passe par V393 (repère piste, chevauchement, côté intérieur/extérieur) puis V413/V404 (certification continue des rectangles balayés). Les mouvements sont générés pour QA avec 18 voitures synchronisées, à partir de la géométrie de chaque circuit. Le test couvre un dépassement intérieur et extérieur par circuit.

## Garde-fous conservés
- Aucune largeur n'est inventée pour Zandvoort ; les marges de bord restent `None`.
- Les corridors Abu Dhabi et Imola gardent leurs statuts provisoires ; ils ne deviennent pas des limites FIA certifiées.
- Aucun changement des règles de priorité, responsabilité, pénalités, Safety Car ou des coefficients sportifs.
- Les mouvements sont des probes synthétiques de QA, pas des trajectoires issues d'une partie réelle.
- Cette livraison raccorde le pipeline de géométrie et de certification continue aux trois circuits ; elle ne prétend pas encore injecter les décisions dans le moteur de course en production.

## Tests
- 6 duels (intérieur/extérieur × 3 circuits), tous attendus sans chevauchement et avec tous les intervalles certifiés.
- Contrôle spécifique que Zandvoort ne reçoit aucune marge de bord fabriquée.
- Régression V415, profils V440/V442 et compilation du pipeline.
- Résultat CI à inscrire après confirmation réelle.
