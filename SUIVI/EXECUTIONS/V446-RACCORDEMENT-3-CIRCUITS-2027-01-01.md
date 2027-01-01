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


## Corrections issues des premières exécutions CI

- Run 53170187986 : échec sur les cas Imola, où le choix du repère de virage n'était pas assez stable pour toutes les positions échantillonnées.
- Run 53170267324 : le contrôle de stabilité trop large ne trouvait pas de fenêtre complète et certains échantillons de transition étaient classés comme si le côté intérieur était déterminé. La sélection de centreline a été alignée sur l'adaptateur V415 déjà testé ; les corridors provisoires V440/V442 sont conservés comme hypothèses uniformes, sans prétendre à des bords mesurés.
- Le test V446 a été corrigé pour n'exiger une attribution intérieur/extérieur que lorsque V393 fournit explicitement un sens de virage résolu correspondant à la fenêtre sélectionnée. Les phases ambiguës ne sont pas forcées dans une catégorie.
- Correctifs : commits `37c7a05a`, `d69264bf`, `7a5fb385`, `acc8bc11`.
- **Statut CI après le dernier correctif : non confirmé**. Les deux runs précédents restent enregistrés comme échecs ; aucun succès final n'est revendiqué tant qu'un run sur le code corrigé n'a pas terminé.


## Validation finale confirmée

- GitHub Actions V446 [run 53170463149](https://github.com/arnorafter/jeu-f1/actions/runs/53170463149), run n°7 : **success**.
- Test d'intégration V446 (six probes intérieur/extérieur × trois circuits) : success.
- Régressions V415 : success.
- Profils gameplay V440/V442 : success.
- Compilation du pipeline V377/V393/V394/V404/V413/V415/V440/V442/V446 : success.
- Le job `three-circuit-continuous-duels` et chacune de ses étapes sont terminés avec conclusion success.
- Les échecs précédents restent dans l'historique et ont servi à corriger le choix de fenêtre et le traitement des phases ambiguës.
