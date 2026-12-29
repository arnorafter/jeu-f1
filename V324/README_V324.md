# V324 — couverture empirique consolidée sur les 18 GP

V324 réimporte dans Git le contenu exploitable du classeur source Calibration_empirique_F1_donnees_reelles_v2.xlsx (SHA-256 consigné dans le JSON), puis le raccorde à la référence V183.

## Résultat exact
- 18 GP dans le calendrier.
- 9 GP avec les six distances télémétriques V183 broad validées par alignement/projection.
- 4 GP avec télémétrie brute agrégée disponible dans le classeur historique, conservée comme indicateurs auxiliaires uniquement.
- 3 GP avec indicateurs télémétriques agrégés seulement (Bahreïn, Silverstone, Spa).
- 2 GP sans télémétrie voiture continue identifiée (Hockenheim, Nürburgring).

Les 4 indicateurs bruts auxiliaires ne sont pas convertis en distances des six caractéristiques : leur définition est différente de la chaîne V183. Les trois sources agrégées conservent leurs champs manquants. Les deux circuits allemands restent géométrie seule.

## Décision de référence
V183 broad reste la seule série sélectionnée pour les six distances lorsqu'un calcul complet a passé les contrôles géométriques. V177/V178 restent historiques. Le Japon conserve 3 833,2 m en sortie de virage et 4 438,7 m en relance.

## Intégrité
Aucune imputation, aucun zéro de remplacement, aucune conversion géométrie → télémétrie, aucune modification de notes pilotes ou de coefficients V4.

Validation : `python -m unittest V324/test_complete_18_gp_source_coverage_v324.py -v`.
