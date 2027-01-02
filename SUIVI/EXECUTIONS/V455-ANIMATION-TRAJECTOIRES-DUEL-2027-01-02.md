# V455 — animation des trajectoires de duel en direct

Date : 2 janvier 2027, 14:00 Europe/Paris

## Livraison
- Le panneau « Trajectoires de duel » de V261 affiche maintenant un canvas qui dessine les deux trajectoires synchronisées reçues dans le snapshot de course.
- Une animation rejoue les échantillons réellement publiés par V377 : deux marqueurs suivent leurs propres positions longitudinales et latérales sur les trajectoires observées.
- La lecture reprend à l'arrivée d'une nouvelle trajectoire. En l'absence de données suffisantes, l'écran reste explicitement en attente ; aucune trajectoire n'est créée à partir des écarts chronométriques ou du classement.
- Ajout d'une régression UI dans V261 vérifiant la présence du canvas, de la fonction d'animation et du statut de lecture.
- Le workflow V261 a été étendu pour exécuter ce test d'écran en plus du test du pont de trajectoire.

## Commits publiés
- `72360d3` — affichage et animation des trajectoires synchronisées.
- `7c41444` — assertion de régression de l'écran live.
- `8821cd2` — ajout du test d'écran au workflow V261.

## CI
- Run V261 déclenché sur le commit `7c41444` : `53300912900`, encore en cours au dernier contrôle.
- Sur le commit `8821cd2`, les workflows de la PR #242 ont été relancés. V261 `53300949688` est en cours ; V86 `53300950373` est en file d'attente.
- V403 `53300949772` est déjà terminé avec succès.
- Aucun résultat final n'est revendiqué pour les contrôles encore actifs.

## Portée et limites
- Il s'agit de l'affichage animé des trajectoires déjà publiées. Le fournisseur de mouvement n'est pas automatiquement raccordé à la simulation de course par cette livraison ; sans publication V377, aucun duel n'apparaît.
- Les règles de dépassement, les dimensions validées, les paramètres sportifs et les calculs V54/V55 ne sont pas modifiés.
- Aucune fusion ni aucun déploiement.
