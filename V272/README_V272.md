# V272 — intégration des chronos de base allemands

## Résultat

Les 18 Grands Prix du calendrier ont maintenant un chrono de base issu de la chaîne V130/V132. Les deux circuits allemands ne sont plus écartés des matrices.

| Circuit | Ancre de qualification | Pilote | Chrono de base (ancre − 1,000 s) |
|---|---:|---|---:|
| Hockenheim | Q2 2018 — 1:12.152 | Valtteri Bottas | 71.152 s |
| Nürburgring | Q2 2020 — 1:25.390 | Lewis Hamilton | 84.390 s |

Sources :
- Hockenheim 2018, compte rendu officiel FIA : https://www.fia.com/news/f1-vettel-takes-home-pole-hockenheim-hamilton-hits-trouble
- Nürburgring 2020, résultats officiels Formula1.com : https://www.formula1.com/en/results/2020/races/1055/germany/qualifying

## Intégration

- V130 : 18 ancres et 18 chronos de base.
- V132 : répartition des 1 350 portions en quatre catégories pour les 18 GP.
- Matrice voiture : 6 équipes × 18 GP = 108 cellules.
- V131/V133 : les deux GP répondent aux filtres individuels et aux filtres d'équipe.
- V129 : absence de référence de course 2024 toujours distincte de l'existence d'une ancre de qualification historique.
- V113 : le panneau Nouvelle partie indique les années des deux ancres historiques.

## Règles préservées

- Les deux références allemandes utilisent Q2 uniquement ; aucun temps Q3 n'est utilisé pour ces ancres.
- Offset voiture parfaite : −1,000 s, inchangé.
- V120 moteur/châssis : inchangé.
- Vitesses par catégorie : toujours provisoires ; aucune loi vitesse/rayon inventée.
- Aucun réglage, score pilote, pondération ou règle sportive modifié.
- Les références allemandes sont historiques et ne sont pas présentées comme des résultats 2024.

## Validation

GitHub Actions — V86 dependency regression :
https://github.com/arnorafter/jeu-f1/actions/runs/52164517416

- Commit testé : `4f024de2d65ea005225f64c624745fce27c318a4`
- Résultat : SUCCESS
- Pytest : 506 passed, 1 skipped, 5 subtests passed
- Audit V198 et dépôt de son artefact : SUCCESS

La réussite de cette suite ne certifie pas la calibration physique complète et ne débloque pas la génération d'une saison : les autres champs obligatoires du contrat V117 restent à intégrer.
