# V386.1 — correction de propagation cumulative du graining

**Date :** 31 décembre 2026, 23hxx Europe/Paris  
**Branche :** `feature/v386-integrated-overtake-tyre-engines`  
**PR :** [#235](https://github.com/arnorafter/jeu-f1/pull/235), ouverte en brouillon, non fusionnée.

## Diagnostic

Le raccord V386 ajoutait correctement la perte de graining au chrono final, mais le traitement des classements intermédiaires n'appliquait la perte qu'à la ligne du tour d'événement. Or `elapsed_s` est cumulatif : la perte acquise au tour 1 doit rester incluse aux tours 2, 3, etc. À l'inverse, `last_lap_s` ne doit être augmenté que sur le tour où la perte est créée.

## Correction additive

- Propagation de la perte cumulée dans `elapsed_s` à partir du tour d'événement et pour les tours suivants.
- Application à `last_lap_s` uniquement sur le tour de l'événement.
- Aucun changement des formules, coefficients ou règles V44/V52/V54.
- Nouveau test sur trois tours vérifiant persistance, absence de double comptage et conservation du temps au tour sur les tours ultérieurs.

## Validation CI

- Commit du correctif moteur : `ec2845153c6791e3b552eab397a54745ea3ce092`.
- Commit du test de régression : `a1df6f64b981341e08428dca0bd91394239f719d`.
- GitHub Actions push run [53052086820](https://github.com/arnorafter/jeu-f1/actions/runs/53052086820) : success.
- Job : imports des moteurs archivés réussis ; tests V386 **6/6 réussis** ; régression V385 réussie ; compilation V377 et V380–V386 réussie.
- La preuve PR du dernier commit est en cours de vérification séparée ; le succès push ne vaut pas preuve PR.

## Périmètre et limites

V386 reste un pont de recherche V385 → V55(V52/V54) + V44. Il n'est pas branché automatiquement aux chemins actifs V103/V261/V318/V319. Les données d'opportunité et de gain restent externes. La validation géométrique latérale réelle en virage reste le verrou prioritaire ; les scénarios QA synthétiques ne certifient pas les dimensions, l'adhérence, la forme des voitures ou le côté de piste.

Aucune version antérieure n'a été remplacée. Aucun paramètre sportif n'a été modifié. Aucun déploiement, aucune dépense, aucune activation de facturation et aucun moyen de paiement.


## Confirmation PR CI

- GitHub Actions PR run [53052125585](https://github.com/arnorafter/jeu-f1/actions/runs/53052125585) : success. Le workflow a validé le code V386, les tests V385 et la compilation ; le code V386 testé est celui du commit `a1df6f64b981341e08428dca0bd91394239f719d`. Les commits suivants dans cette PR ne modifient que la documentation et le suivi.
- PR #235 reste ouverte en brouillon et non fusionnée. Le contrôle final du statut PR est distinct de la réussite CI.
