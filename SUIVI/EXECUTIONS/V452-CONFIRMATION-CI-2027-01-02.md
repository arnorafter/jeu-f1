# V452 — confirmation CI après correctif

Date : 2 janvier 2027, 08:41 Europe/Paris

Le workflow V452 a terminé avec succès sur le commit de code corrigé `55b22e15608a79bb19f8c86c00cb3505c338a993`.

- GitHub Actions run : [53267406994](https://github.com/arnorafter/jeu-f1/actions/runs/53267406994)
- Conclusion : `success`
- Tests : **23/23 réussis** (6 V452, 6 V451, 6 V450, 5 V393).
- Compilation : `python -m compileall -q V377 V393 V450 V451 V452`, réussie.
- Le premier échec V452 (run 53267383099) a bien été corrigé ; la nouvelle exécution est verte.

La branche de travail est maintenant à `9b9fb1669bce1f8f1e648604d40fa303c4a3b6d9`. La PR #242 reste ouverte en brouillon, base `feature/v392-conservative-swept-clearance`, tête `feature/v393-track-frame-duel-geometry`. Aucun merge n'a été effectué.

Cette CI valide le pont technique avec des fixtures QA synthétiques. Elle ne fournit toujours pas les dimensions réelles et sourcées des 18 voitures, et V395 n'est pas encore raccordée à V452 en production. Le verrou de latéralité n'est donc pas levé. Le cumul de pilotage reste à 87 %, delta 0 point.


## Correction de tête après archivage

Après l'ajout du présent rapport et du relevé central append-only, la tête de branche a avancé une nouvelle fois pour archiver ces deux documents. Le SHA final est `f3d2e6af19519c687f8540428115fb71b17c1465`. Le code V452 testé par le run 53267406994 reste celui du commit `55b22e15608a79bb19f8c86c00cb3505c338a993` ; seuls les documents de suivi ont été ajoutés ensuite.


Dernière précision de traçabilité : l'ajout de cette correction a créé le commit `3bc462e02571220d5ee3b6b99cefc32018b7bfb1`, qui est la tête de branche au dernier contrôle. Il s'agit uniquement d'un ajout au rapport ; le code testé reste inchangé.
