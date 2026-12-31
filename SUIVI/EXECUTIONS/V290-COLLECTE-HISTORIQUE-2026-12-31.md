# Exécution F1 — 31 décembre 2026 — collecte météo historique V290

## Travail effectué
- Analyse de l'artefact V290 du run 52349918564 : 15/18 GP avaient des observations OpenF1 de la session Race. Échecs : Canada (404 de sélection du lieu), Hockenheim (FastF1 DataNotLoadedError), Nürburgring (FastF1 DataNotLoadedError).
- Correction du lieu OpenF1 du Canada vers « Montréal » et ajout d'un test unitaire dédié.
- Clarification de la provenance du collecteur : OpenF1/FastF1 historique.
- Réactivation de la collecte des 18 sessions dans le workflow V290, avec publication de l'artefact même si le collecteur échoue sur des références manquantes.
- Aucune valeur météo n'est inventée ou utilisée comme substitution.

## Validation en attente
Workflow [52960284377](https://github.com/arnorafter/jeu-f1/actions/runs/52960284377) déclenché. Résultat du run [52960442646](https://github.com/arnorafter/jeu-f1/actions/runs/52960442646) : tests V290 réussis, collecte réelle 16/18, artefact [18326833925](https://github.com/arnorafter/jeu-f1/actions/runs/52960442646/artifacts/18326833925). Canada corrigé et Chine collectée après limitation de débit. Seuls Hockenheim 2019 et Nürburgring 2020 restent en échec FastF1 DataNotLoadedError.

## Périmètre non travaillé
Aucun coefficient V46, fenêtre V255, règle de pneus, chrono, usure ou moteur de production modifié.
