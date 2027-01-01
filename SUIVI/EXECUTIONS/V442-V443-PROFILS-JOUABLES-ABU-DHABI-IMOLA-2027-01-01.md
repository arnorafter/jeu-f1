# V442–V443 — Profils de jeu provisoires Abu Dhabi et Imola

Date : 1 janvier 2027

## But
Rendre les deux circuits chargeables par des profils de jeu cohérents, sans attendre un relevé de bords au centimètre. Les approximations sont explicitement limitées au gameplay et à la QA.

## Abu Dhabi — V442
- Profil mouvement : adaptateur V223 existant, circuit « Abu Dhabi ».
- Centreline : Yas Marina GP 2021+, relation OSM 11378665, 351 coordonnées source fermées, re-échantillonnées à 10 m.
- Géométrie duel : 530 stations environ, corridor nominal uniforme 12 m (6 m par côté), provenant de l'hypothèse QA V437.
- Métadonnées : 5 281 m FIA, 16 virages, antihoraire, 58 tours.
- Écart centreline source calculée/FIA : environ +15,9 m (+0,30 %), dans la tolérance de cohérence du profil.
- Module : `V442/abu_dhabi_gameplay_circuit_v442.py`.
- Test : `V442/test_abu_dhabi_gameplay_circuit_v442.py`.

## Imola — V440
- Profil mouvement V223 + géométrie V394, chargée avec opt-in explicite sur le corridor QA uniforme de 9 m (4,5 m par côté).
- Métadonnées : 4 909 m FIA, 19 virages, antihoraire, 63 tours.
- Le test de chargement a été corrigé : la source V396 comporte 83 points et non 84. Aucune coordonnée n'a été ajoutée ou modifiée.
- Modules : `V440/imola_gameplay_circuit_v440.py` et test associé.

## Abu Dhabi — duels pleine boucle
V440 conserve 32 probes synthétiques, intérieur et extérieur sur chacun des 16 marqueurs de virage : 0 chevauchement, 0 intervalle non résolu, côté intérieur stable et marges QA positives lors de l'exécution précédente. Ces marqueurs sont des repères de zone, pas des apex FIA exacts.

## Limites explicites
- Les profils sont chargeables par code et utilisables pour QA/gameplay provisoire ; cela ne signifie pas que les limites réelles de piste sont certifiées ni que les profils ont été branchés dans un menu graphique de sélection de GP.
- Abu Dhabi : largeur uniforme 12 m, hypothèse QA, non mesurée localement.
- Imola : largeur uniforme 9 m, hypothèse de gameplay, non mesurée localement.
- Aucune pénalité track limits ni décision de responsabilité en course réelle ne doit être dérivée de ces corridors.
- Aucun changement des règles sportives, de la physique, des pénalités ou de la Safety Car.

## CI
Le workflow V396 inclut maintenant V440 et V442 dans unittest et compileall. Le run déclenché sur le commit courant est en attente ; aucun succès global n'est revendiqué avant son résultat.

PR #243 reste draft. Aucun merge ni déploiement.
