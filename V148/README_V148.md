# V148 — protocole de comparaison contrôlée, Australie

V148 prépare les trois validations demandées sans fabriquer de données ni modifier les règles gelées.

## Résultats produits
- Chrono de base Australie réparti en quatre catégories physiques par V132.
- Matrice des six gains/pertes moteur + châssis officiels V120.
- Comparaison Ferrari / Benetton sur un chrono neutre identique, à pilote et réglages constants.
- Projection arithmétique sur dix tours du seul différentiel statique voiture.
- Extraction des 12 caractéristiques officielles des trois pilotes Ferrari pour préparer le test pilote.

## Limites importantes
- Le différentiel moteur/châssis V120 est un gain total par tour. Aucune ventilation en secondes par secteur n'est validée ; V148 ne l'invente pas.
- Les notes pilote officielles sont disponibles, mais aucun adaptateur approuvé ne convertit leurs 12 caractéristiques en secondes. V148 ne prétend donc pas que les pilotes produisent déjà des chronos différents dans V132.
- Les données OpenF1 australiennes versionnées pour l'analyse V143–V147 contiennent un tour de référence par pilote, six pilotes, pas dix tours par pilote. Les répétitions ne sont pas synthétisées.
- Les temps de secteur V132 reposent sur les vitesses de catégorie provisoires et l'ancre de qualification 2024 −1,000 s. Ils ne sont pas des chronos sectoriels FIA directement mesurés.

## Référence voiture contrôlée
Ferrari contre Benetton est retenu car l'écart de potentiel V120 en Australie est le plus élevé des six écuries. Les deux voitures reçoivent le même chrono neutre ; le seul différentiel appliqué est celui du référentiel gelé V120.

## Tests
`python -m pytest -q V148/test_f1_australia_controlled_comparison_v148.py`

V148 est un livrable de recherche et de vérification ; aucune règle, note, pondération ou constante de production n'est modifiée.
