# V234 — contrôle du mouvement sur les 18 circuits

## Objectif
V234 ajoute un test de bout en bout qui exécute la chaîne technique déjà présente
V223 → V161 → V160 → V92 sur chacun des 18 Grands Prix, et pas seulement sur un
circuit de démonstration.

## Vérifications
- Les 18 circuits officiels sont parcourus dans l'ordre validé.
- Les 18 voitures sont présentes à chaque image de simulation.
- Les échantillons de progression et de télémétrie contiennent les 18 voitures.
- L'usage des vitesses de piste provisoires reste soumis à une autorisation explicite.
- Les valeurs physiques synthétiques restent des données de test, jamais des
  caractéristiques de production.

## Limite importante
Ce contrôle valide le raccordement logiciel sur les 18 pistes. Il ne valide pas
le réalisme physique : les accélérations, freinages et vitesses maximales de test
sont synthétiques et les profils de vitesse V223 restent provisoires. Les valeurs
physiques approuvées pour les 18 voitures et les profils mesurés des circuits
restent nécessaires avant activation sportive.

## Test
`python -m unittest V234.test_all_circuit_motion_regression_v234 -v`

Aucune règle sportive, note, pondération ou coefficient gelé n'est modifié.
