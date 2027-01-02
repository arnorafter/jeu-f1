# V395 — raccordement des dimensions de roues au contrôle de limites de piste

Date : 2 janvier 2027, 09:02 Europe/Paris
Branche : `feature/v393-track-frame-duel-geometry`
Tête de branche après correction : `85348387ad9a86cf8ded405e882d64d9c4a99cc6`

## Travail effectué

- V395 expose maintenant deux entrées facultatives explicites : `wheelbase_m_by_car` et `wheel_track_m_by_car`.
- Ces entrées sont transmises à V393, qui calcule alors le nombre de roues hors limites à partir de l'empattement, de la voie et de la pose orientée. Sans les deux cartes, le résultat reste inconnu : aucune dimension n'est déduite de la longueur ou de la largeur de carrosserie.
- Les fixtures V395 fournissent des valeurs synthétiques QA explicites (2,8 m et 1,6 m). Elles ne constituent pas des dimensions réelles et ne sont pas utilisées comme données de course.
- Aucun paramètre sportif, aucune dimension réelle de voiture, aucune règle de priorité, aucun coefficient et aucune donnée de circuit historique n'ont été modifiés.

## Validation observée

Sur le commit `85348387ad9a86cf8ded405e882d64d9c4a99cc6` :
- Workflow **V393 Track-Frame Duel Geometry** #53269881262 : succès. Le job a exécuté 17 tests V393/V394/V395, 21 tests du scénario V394/V395 et 6 tests V385 ; aucune erreur dans les logs.
- Workflow **V386 Integrated Overtake and Tyre Engines** #53269881267 : succès.
- Workflow **V413 Continuous Duel Acceptance Gate** #53269881282 : succès.
- Workflow **V396 Full Calendar Track Geometry** #53269881285 : encore en cours au moment de ce relevé ; aucune conclusion n'est revendiquée.

## Limite restante

Le branchement V395 accepte désormais des dimensions de roues explicites, mais l'adaptateur de manifeste sourcé V450/V451/V452 n'est pas encore appelé par V395. Les données sourcées et complètes des 18 voitures ne sont donc pas raccordées au pipeline de course. Le verrou de latéralité n'est pas levé et l'avancement fonctionnel reste inchangé à 87 %.

Prochaine tâche : connecter V395 à V452, en conservant le refus fail-closed tant que le manifeste sourcé ne couvre pas exactement les 18 voitures. Ne pas démarrer les travaux incidents/pénalités/Safety Car avant clôture de la latéralité.

Aucune fusion, aucun déploiement, aucune dépense, aucune activation de facturation et aucun ajout de moyen de paiement.


## Confirmation postérieure — 2 janvier 2027, 09:06 Europe/Paris

- Le workflow V396 Full Calendar Track Geometry #53269881285 a terminé avec succès sur le commit `85348387ad9a86cf8ded405e882d64d9c4a99cc6`.
- Les validations V393, V386 et V413 précédemment citées restent vertes. Le changement V395 et ses régressions ciblées sont donc validés par les workflows concernés.
- Cette réussite ne change pas la limite documentée : V395 n'appelle pas encore l'adaptateur source-backed V452. Le manifeste réel des 18 voitures reste à raccorder ; aucune dimension réelle n'a été ajoutée et le verrou de latéralité reste ouvert.
