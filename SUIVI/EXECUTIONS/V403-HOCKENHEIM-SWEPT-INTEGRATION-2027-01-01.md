# V403 — intégration du balayage conservatif V402 à Hockenheim — 1 janvier 2027

## Objectif
Raccorder l'audit d'intervalle balayé déjà présent en V402 à la géométrie Hockenheim validée en recherche par V401, sans créer une seconde implémentation concurrente de V402.

## Changement additif
- Nouveau test d'intégration `V403/test_hockenheim_swept_integration_v403.py`.
- Le scénario V395/V393 produit les poses XY réelles sur le centreline Hockenheim ; V402 analyse ensuite chaque intervalle entre les cinq poses.
- Le cas intérieur avec marge doit rester sans chevauchement aux instants observés ; le cas intérieur trop serré doit rester rejeté.
- Le test vérifie que les intervalles sont tous classés soit « certifiés dégagés » sous l'enveloppe circulaire conservative, soit « non résolus ». Un intervalle non résolu n'est jamais assimilé à une collision.
- Workflow dédié : `.github/workflows/v403-hockenheim-swept-integration.yml`.

## Correction de périmètre pendant le cycle
Une première tentative a créé un raffinement temporel V402 distinct alors qu'un module V402 de balayage conservatif existait déjà sur la branche de base. Les trois fichiers redondants créés dans ce cycle ont été supprimés par des commits explicites ; aucun fichier historique n'a été remplacé. Le module canonique `V402/swept_world_duel_v402.py` est conservé et utilisé par V403.

## Limites
Le balayage V402 est conservatif sous hypothèse de centres interpolés linéairement et de cercles circonscrits aux rectangles. Il peut laisser des intervalles non résolus ; ce n'est pas un solveur de rectangles tournants ni une validation runtime du moteur actif. Hockenheim reste un candidat de recherche, non accepté en production.

## Validation
Workflow V403 déclenché sur la branche et la pull request ; résultat à confirmer. Aucun test local revendiqué.

## Gouvernance
Aucun paramètre sportif, dimension de référence, chrono, règlement, résultat historique ou statut de production modifié. Aucun merge, déploiement, paiement ou activation de facturation.


## Correctif de régression V402 — 1 janvier 2027

- La première CI V403 a révélé une assertion erronée dans le test unitaire V402 préexistant : le segment (8,8) → (12,8) est à une distance minimale de √128 m de l'origine, et non de 8 m. Le calcul du moteur était correct ; seule l'attente du test était fausse.
- Assertion corrigée pour attendre √128 m. Aucun code de calcul V402, aucune géométrie, dimension ou règle sportive modifiés.
- Commit correctif : 855f80476467db15b2d67d1b20ba6883c1b93f2f. Revalidation CI déclenchée ; résultat à confirmer.


## Confirmation CI — 1 janvier 2027

- GitHub Actions PR run [53110572430](https://github.com/arnorafter/jeu-f1/actions/runs/53110572430) : success. Le test d'intégration V403, la régression V402/V401/V393/V394/V395 et la compilation V393–V403 sont verts.
- GitHub Actions V396 PR run [53110572383](https://github.com/arnorafter/jeu-f1/actions/runs/53110572383) : success ; V396, V393/V394/V395, V362/V375 et compilation réussis.
- V401 push run [53110551047](https://github.com/arnorafter/jeu-f1/actions/runs/53110551047) : success.
- Le test V402 corrigé est couvert dans le run V403 (étape de régression réussie). Le workflow V402 historique a produit des exécutions en échec avant la correction ; aucune réussite distincte de ce workflow n'est revendiquée.
