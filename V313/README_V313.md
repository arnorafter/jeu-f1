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
