# Addendum append-only — V301 — 28 décembre 2026

Branche : `feature/v295-season-rain-integration` · PR #177 · base `feature/v294-rain-slick-physics`.

## Comparaison appariée avec contrôle d'intensité nulle

V301 ajoute `run_paired_rain_comparison_v301` au-dessus de V300. L'appelant doit fournir explicitement une intensité `0.0` dans sa liste ; le module ne l'ajoute jamais automatiquement. Chaque autre scénario est comparé aux mesures de ce contrôle, avec deltas pour tours RAIN, tours NONE et course entière.

**Important : le contrôle 0.0 n'est pas une course sèche.** Il conserve les mêmes marqueurs V292 RAIN/NONE mais applique une intensité physique V40 égale à zéro sur ces tours. Il permet d'isoler les écarts imputables à l'intensité d'entrée, pas de comparer pluie et absence de pluie.

## Garde-fous

- Statut `EXPLORATORY_NOT_APPROVED`.
- Les intensités doivent toutes être explicites ; aucun défaut ni conversion de `track_wetness`.
- Aucun composé humide, aucun changement de coefficient V40/V41, aucun branchement automatique V261.
- Aucun paramètre de production ni règle sportive modifié.
- Le runner de CI publie un JSON de comparaison appariée.

## Fichiers

- `V301/paired_rain_comparison_v301.py`
- `V301/test_paired_rain_comparison_v301.py`
- `V301/run_paired_rain_comparison_v301.py`
- `V301/README_V301.md`
- Workflows ciblé V295/V296 et régression V86 mis à jour pour exécuter les tests V301.

## Validation CI

- CI ciblée : [run 52363537862](https://github.com/arnorafter/jeu-f1/actions/runs/52363537862), en file d'attente au moment de ce relevé.
- Régression générale : [run 52363540649](https://github.com/arnorafter/jeu-f1/actions/runs/52363540649), en file d'attente au moment de ce relevé.

Aucun résultat n'est présumé avant la fin des deux workflows. Aucun gain de progression globale revendiqué à ce stade. Pas de Q3, pas de merge/rebase/déploiement, aucune dépense ni facturation.


### Validation ciblée et rapport apparié — 28 décembre 2026

- CI V295/V296 [run 52363537862](https://github.com/arnorafter/jeu-f1/actions/runs/52363537862) : **89 tests réussis et 15 sous-tests réussis**.
- Rapport V300 conservé : [artefact v300-rain-sensitivity-report](https://github.com/arnorafter/jeu-f1/actions/runs/52363537862/artifacts/18078458196).
- Nouveau rapport V301 généré et téléversé : [artefact v301-paired-rain-comparison](https://github.com/arnorafter/jeu-f1/actions/runs/52363537862/artifacts/18078691861).
- Le JSON contient quatre scénarios explicites : contrôle 0.0, puis 0.25 / 0.50 / 0.75 ; chaque scénario fournit ses deltas par rapport au contrôle. Le contrôle 0.0 conserve le calendrier RAIN/NONE et n'est pas assimilé à une course sèche.
- Régression générale V86 [run 52363540649](https://github.com/arnorafter/jeu-f1/actions/runs/52363540649) toujours en cours au moment de ce relevé ; résultat à confirmer.


### Régression générale V86 validée — 28 décembre 2026

- Workflow V86 [run 52363540649](https://github.com/arnorafter/jeu-f1/actions/runs/52363540649) : **579 tests réussis, 1 ignoré et 22 sous-tests réussis**.
- Cette suite générale inclut les tests V299, V300 et V301 ainsi que le moteur intégré, Safety Car, météo et les dépendances historiques.
- CI ciblée V301 déjà verte : 89 tests + 15 sous-tests ; artefact comparatif V301 disponible dans le run 52363537862.
