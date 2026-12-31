# Addendum append-only — V296 — 28 décembre 2026, 18h10 Europe/Paris

Ce fichier complète sans réécrire l'historique de SUIVI/AVANCEMENT_HORAIRE.md. Il est rattaché à la branche feature/v295-season-rain-integration et à la PR #177.

## V296 — raccord du résultat météo au dashboard V104

- Ajout de V296/rain_season_dashboard_v296.py : projection des classifications V95 et du championnat V96 calculés par V295 dans le contrat de dashboard V104 déjà consommé par l'API V111.
- Le JSON conserve les champs historiques du dashboard et ajoute weather_by_gp ainsi que weather_integration (provenance V292/V294/V295, déterminisme et périmètre slicks uniquement).
- Les références historiques attachées aux plans sont conservées comme métadonnées descriptives.
- Publication atomique vers un fichier .json ; un dashboard de saison déjà existant est refusé et n'est pas remplacé.
- Le raccord ne contourne pas la readiness V118/V119 et n'active pas le lancement réel depuis l'interface. Les entrées de production non résolues restent bloquantes.
- Ajout d'un test de bout en bout sur les 18 GP : contrat V104, 18 classements de 18 voitures, 18/6 championnats, 18 rapports météo, cohérence des points et protection contre l'écrasement.
- Workflow .github/workflows/v295-season-rain.yml étendu pour exécuter les tests V295 et V296.

## Commits publiés

- Code V296 : a9130742cf2529924441fd162b7e0ec5cba31865
- Tests V296 : 2c59b4d2304968b4bd41e9d9a14cd6c31d471674
- Documentation V296 : 9ae9ce6b3206c54b18b006b981d9cb57cb05a79a
- Workflow CI V295/V296 : 4ddcc0d917572576e531b18c55b7daea6d7ab931

## Validation

Les tests GitHub Actions V295/V296 sont déclenchés par le commit du workflow. Aucun résultat n'est présumé avant lecture du run. Aucun merge, déploiement, dépense ou activation de facturation. Aucun Q3 ni changement de règle sportive.


## Correction et relance CI — 28 décembre 2026, 18h13 Europe/Paris

- Le premier run combiné [52344821458](https://github.com/arnorafter/jeu-f1/actions/runs/52344821458) a exécuté les 5 tests V295 avec succès et échoué sur un seul contrôle V296 : le test comparait l'ordre des clés d'un objet JSON alors que la sérialisation canonique trie ces clés. Le calendrier officiel lui-même était inchangé.
- Correction limitée au test : comparaison de l'ensemble des 18 clés météo, tandis que l'ordre du calendrier reste contrôlé séparément dans `grand_prix_order`.
- Commit de correction : `f8322b483321248d123fa0ba249fa728d9ae0b00`.
- Nouveau run push [52344967335](https://github.com/arnorafter/jeu-f1/actions/runs/52344967335) : en cours lors de ce relevé. Aucun succès n'est présumé.


## Validation V296 — 28 décembre 2026, 18h14 Europe/Paris

- Correction V296 validée sur le commit code/test `f8322b483321248d123fa0ba249fa728d9ae0b00`.
- GitHub Actions push [run 52344967335](https://github.com/arnorafter/jeu-f1/actions/runs/52344967335) : **success, 6 tests réussis en 1,29 s** (5 V295 + 1 V296).
- GitHub Actions pull_request [run 52344982072](https://github.com/arnorafter/jeu-f1/actions/runs/52344982072) : **success**.
- La suite vérifie la simulation pluvieuse sur 18 GP, la conversion au schéma dashboard V104, les 18 classements de 18 voitures, les championnats 18 pilotes/6 équipes, les métadonnées météo et le refus d'écrasement.
- La non-régression V294 [run 52344982149](https://github.com/arnorafter/jeu-f1/actions/runs/52344982149) était encore en cours lors de ce relevé ; aucun résultat n'est présumé.
- Le contrôle d'ordre a été corrigé dans le test seulement : le calendrier reste validé dans grand_prix_order, les clés d'un objet JSON ne portent pas d'ordre sémantique.
- PR #177 reste en brouillon et non fusionnée. Aucune règle sportive, aucun coefficient, aucun chrono, aucune donnée historique et aucun parcours de lancement n'ont été remplacés.


## Régression pluie V294 terminée — 28 décembre 2026, 18h15 Europe/Paris

- GitHub Actions V294 pull_request [run 52344982149](https://github.com/arnorafter/jeu-f1/actions/runs/52344982149) : **success, 9 tests et 7 sous-cas réussis en 0,17 s**.
- Les validations V295/V296 push et pull_request restent vertes : [52344967335](https://github.com/arnorafter/jeu-f1/actions/runs/52344967335) et [52344982072](https://github.com/arnorafter/jeu-f1/actions/runs/52344982072).
- Aucune régression connue dans le périmètre V294/V295/V296 après le raccord du dashboard.
