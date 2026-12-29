# V313 — réconciliation des sources V177 / V178 / V183

## Résultat exact

Vérification des CSV V177 et V178 et du JSON V183 conservés dans le dépôt :

- Sur Bahreïn, Silverstone et Spa, les quatre volumes freinage/virage V178 sont strictement identiques aux valeurs V177 (12 cellules sur 12).
- Sur ces mêmes circuits, les deux volumes d'accélération changent (6 cellules sur 6).
- Sur Canada, Japon et Autriche, V183 large diffère de V178 sur les six catégories (18 cellules sur 18), dont les 12 cellules freinage/virage et les 6 cellules accélération.

Cela affine le diagnostic V312 : le changement V177 → V178 sur les trois circuits d'origine est bien circonscrit aux définitions d'accélération. La divergence V178 → V183 est plus large et touche aussi le freinage et les virages.

## Code source retrouvé

- V177/f1_event_based_six_features_v177.py existe : c'est un validateur des résultats, pas le moteur complet de calcul.
- V178/f1_seven_circuit_event_validation_v178.py existe : c'est également un validateur, pas le générateur du replay.
- V183/v183_event_definition_comparison.py existe sur la branche v183-six-feature-definition-comparison : le calcul V183 est donc inspectable et sa méthode GPS/centerline, lissage et affectation est conservée.
- Le générateur original V178 et ses sorties intermédiaires intervalle par intervalle ne figurent pas dans l'arbre V178 conservé.
- L'artefact GitHub Actions V180 référencé par V183 n'est plus listé parmi les artefacts accessibles de son run lors de cet audit.

## Décision

Le contrôle numérique et la provenance sont finalisés ; la réconciliation algorithmique ne l'est pas. On ne peut pas attribuer honnêtement les 18 écarts V178/V183 à un seul mécanisme sans le replay V178 ou ses traces intermédiaires. V313 verrouille les constats et interdit toute promotion prématurée.

Aucun temps pilote, aucune note, aucun coefficient V4 et aucune règle du jeu ne sont modifiés. Les notes FP/FM/VR/VL/AP/AM et les 12 notes générales restent intactes.

## Reproduction

`PYTHONPATH=. python -m pytest -q V313/test_v177_v178_v183_source_reconciliation_v313.py`

## Provenance vérifiée dans Git

- V177 : `V177/event_based_six_features_v177.csv` et `V177/event_based_six_features_v177.json`, branche historique `v178-seven-circuit-event-validation`.
- V178 : `V178/seven_circuit_event_validation_v178.csv` et `V178/seven_circuit_event_validation_v178.json`, même branche historique.
- Les deux manifestes déclarent la géométrie `Calcul_geometrie_portions_18_circuits_v1.xlsx`, SHA-256 `91e1d41b22943d239a314f926a954841c601616e7dce7cc2e75670fe4d0d969e`.
- Les deux manifestes déclarent le classeur télémétrique `OpenF1_4_GP_2024_telemetrie.xlsx`, SHA-256 `d89f7c8e54ce52fa375432026928c88a6918b9f05c4f465253dd27a82b933e36`.
- V178 référence aussi `DONNEES_F1_COMPLETES_RESULTATS.zip`, SHA-256 `cf65f98ae2b3612ab066eace5baac57573531b94406449a5737bcf3a2f9a5d10`. Le binaire n'est pas présent dans la bibliothèque de fichiers ni dans l'arbre Git consulté ; la recherche de bibliothèque n'a retrouvé que des classeurs de suivi qui en décrivent le contenu.
- V183 référence l'artefact `v180-openf1-qualifying-raw`, run `51145620029`, SHA-256 `0094b6dd006b874685969ee534d69a0508d5c911b171ef2fdd7922a181192dc6`. L'API Actions ne retourne plus d'artefact pour ce run.

La CI du commit `30d6b6253160f262f164d980f6d5a20573ac90f7` a réussi : V306, V307, V308, V309, V310, V311, V312 et V313 sont tous verts.
