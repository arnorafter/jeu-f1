# V455 — validation de la géométrie d'entrée du visuel

Date : 2 janvier 2027, 16:03 Europe/Paris

## Contrôles de départ
- Dépôt : `arnorafter/jeu-f1`.
- Branche de travail : `feature/v393-track-frame-duel-geometry`.
- PR #242 : ouverte, non fusionnée ; branche de référence du dépôt : `main`.
- HEAD observé avant modification : `fb234fbda8c73242f915d70ee063b513ae69eaaa`.
- Les workflows V455 run 53303815230 et V261 run 53303891806 ont terminé avec succès sur une tête antérieure.
- Les workflows V413 run 53307246406 et V450 run 53307246308 ont également terminé avec succès sur fb234fb.
- Continuité et tableau de suivi consultés dans `SUIVI/CONTINUITE_INTER_DISCUSSIONS.md` et `SUIVI/AVANCEMENT_HORAIRE.md`.

## Modification ciblée
Le constructeur du visuel V455 vérifie maintenant le tracé avant de projeter les voitures :
- longueur de circuit finie et strictement positive ;
- au moins deux points ;
- coordonnées et distances finies ;
- distances strictement croissantes et comprises dans le tour.

Ces gardes évitent qu'une géométrie invalide ne produise des marqueurs incohérents ou une interpolation non déterministe. Aucun tracé, dimension, paramètre de course, règle sportive ou résultat antérieur n'est modifié.

## Tests ajoutés
- longueur de circuit non finie ;
- distances de centreline non monotones ;
- coordonnée de centreline non finie.

Les tests existants de grille complète, identifiants uniques, progression finie et affichage des 18 circuits sont conservés.

## Commits
- `0a393d1` — validation de la géométrie avant projection visuelle.
- `2cbfb63` — tests de régression.

## CI
- Workflow V455 Live Full-Grid Circuit Visual, run `53314666432`, déclenché sur le commit `2cbfb63`.
- Statut au moment de ce rapport : `in_progress`. Aucun résultat de test post-modification n'est revendiqué avant la fin du workflow.

Aucun merge, rebase, déploiement, paiement ou activation de facturation.
