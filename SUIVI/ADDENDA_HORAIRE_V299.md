# Addendum append-only — V299 — 28 décembre 2026

Branche : feature/v295-season-rain-integration · PR #177 · base feature/v294-rain-slick-physics.

## Pont physique V101 ↔ V294

L'inspection du code a montré que V101 appelle déjà `config.validate(cars)` de manière polymorphique et lit `config.rain_by_lap` à chaque tour avant de transmettre l'intensité à `LapConditions` V40. V294 fournit précisément une sous-classe de configuration qui conserve le contrôle fail-closed de V91 tout en autorisant une table de pluie explicite. Le pont manquant était donc un adaptateur de composition, pas une réécriture du moteur.

V299 fournit :
- `simulate_live_race_with_rain_schedule_v299` : prend une configuration sèche V91 et une table explicite tour → intensité, construit une `RainEnabledRaceConfigV294` et appelle la vraie boucle V101.
- `simulate_procedural_live_race_v299` : convertit les marqueurs RAIN/NONE de V292 via le validateur V294, avec `rain_intensity` obligatoire fourni par l'appelant, puis exécute V101.
- Les callbacks V101 (contrôle d'événements et commandes joueur par tour) restent disponibles.
- Le journal physique vérifie les 18 voitures sur chaque tour, les effets de pluie V40 sur slicks et l'avertissement de modèle slick-only.

## Limites conservées
- V299 ne convertit pas l'humidité de piste V292 en intensité de pluie V40.
- Aucune intensité par défaut, seuil, coefficient ou compound intermédiaire/pluie n'est créé.
- L'adaptateur V299 n'est pas activé automatiquement dans V261 : la session live reste fail-closed tant qu'une politique d'intensité explicite n'est pas approuvée.
- Aucun coefficient V40/V41, barème, chronométrage, règle sportive, classement ou résultat historique n'est modifié.

## Tests
CI ciblée [run 52352085184](https://github.com/arnorafter/jeu-f1/actions/runs/52352085184) : **84 tests réussis et 10 sous-tests réussis en 39,60 s**. Les tests V299 couvrent le pont V101/V294 sur 18 voitures, les marqueurs V292, les callbacks par tour, les entrées ambiguës et l'intensité hors bornes.

La régression générale V86 [run 52352351593](https://github.com/arnorafter/jeu-f1/actions/runs/52352351593) est déclenchée et en attente ; aucun résultat n'est présumé.

## Commits
- 4a12520 — pont V299.
- f891860 — tests V299.
- 502e9d7 — documentation V299.
- 76a8bca — workflow ciblé.
- 05a7eba — inclusion V299 dans la régression générale.

PR #177 reste en brouillon et non fusionnée. Aucun déploiement, service externe, coût ou facturation.


## Complément — régression générale V86 validée — 28 décembre 2026

- GitHub Actions V86 [run 52352351593](https://github.com/arnorafter/jeu-f1/actions/runs/52352351593), commit testé `05a7eba8d61813a8d6af6b4882beb3efa03fe139` : **574 tests réussis, 1 ignoré et 17 sous-tests réussis en 69,24 s**.
- Le job de régression intégré est entièrement vert, y compris les modules V299 inclus dans la suite. Les étapes de récupération des contextes V190/V192, audit GPS ponctuel V198 et publication de l'artefact ont également réussi.
- Résultat V198 à distinguer du statut CI : 48 événements candidats sur 18 circuits ; 35 comparaisons position GPS ponctuelles (23 accords, 12 désaccords), 12 cas sans centerline V141 et 5 sans tour correspondant. **0 dépassement confirmé** par cet audit. Aucun événement n'est requalifié automatiquement.
- V299 est donc validé par les tests ciblés et la régression globale. Cela ne lève pas les limites de calibration pluie : aucune conversion humidité de piste → intensité, aucune intensité par défaut, aucun pneu intermédiaire/pluie et aucun effet activé automatiquement dans V261.
- Aucun pourcentage global supplémentaire : la porte de lancement et les tâches restantes ne sont pas clôturées. PR #177 reste en brouillon et non fusionnée. Aucun déploiement, service externe, coût ou facturation.
