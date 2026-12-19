# V89 — transition de libération des retardataires

## Objectif
V89 complète l'adaptateur V86/V87 en exposant explicitement la transition
`release_lapped_cars`, absente du pont V88. La décision reste un paramètre
booléen explicite du directeur de course : le code ne décide pas seul de libérer
les retardataires.

## Contrat
- Consomme un snapshot homogène de fin de tour V86.
- Réutilise les validations de snapshot du pont V88.
- N'autorise la transition que lorsque la file est constituée.
- Conserve l'ordre calculé par le contrôleur V87 et n'autorise pas les dépassements
  pendant la phase de libération.
- Ne crée aucune distance spatiale, vitesse de Safety Car, donnée de retraite ou
  procédure VSC.

## Tests
Cinq tests ciblent la libération activée/désactivée, l'état préalable requis,
le type strict de décision et la séquence complète jusqu'au drapeau vert.
Les tests de cette version ne remplacent pas une intégration dans la boucle V86.

## Limites
Le moteur V86 dépend toujours des modules historiques V40/V41/V50/V51 absents
du dépôt courant. Une course complète intégrée ne peut donc pas être revendiquée.
Aucune règle, valeur ou coefficient validé n'est modifié.
