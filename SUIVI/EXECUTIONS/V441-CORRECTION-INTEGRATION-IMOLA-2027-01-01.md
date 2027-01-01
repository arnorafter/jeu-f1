# V441 — Correction et validation de l'intégration jouable Imola

Date : 2027-01-01

## Correction
Le premier run complet après ajout du profil V440 a révélé une erreur d'adaptation : V393 nomme la station longitudinale `distance_m`, et non `s_m`. Le constructeur du corridor provisoire utilisait le mauvais attribut. Correction appliquée dans V394.

## Profil de jeu
V440 expose désormais un profil Imola combinant le profil de mouvement V223 et le corridor duel V394. Métadonnées FIA F1 2025 : 4 909 m, 19 virages, sens antihoraire, 63 tours. Le corridor de 9 m reste une approximation uniforme de gameplay et ne certifie pas les limites réelles.

## Validation
Le run précédent V396 #351 (53147897412) a échoué sur l'attribut incorrect, avec 5 erreurs dans 91 tests. La correction est commitée sous `070de11abd92fe3dfb51ceff5029ec9b5e2ef393`. La CI correspondante n'est pas encore apparue dans l'API au moment de ce rapport ; aucun succès n'est revendiqué.

## Portée
Le profil de jeu est créé et sélectionnable par son loader V440, mais son branchement dans l'interface/menu de sélection active de course reste à confirmer. PR #243 reste draft. Aucun merge ni déploiement.
