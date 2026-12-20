# V98 — raccordement Safety Car à une manche de course

## Statut
**Première couche d'orchestration post-simulation implémentée ; intégration dynamique non livrée.**
Cette version est additive. V87, V89, V91 et V97 restent inchangées.

## Fonctionnalités
- `SafetyCarPlanV98` impose un plan explicite et ordonné : déploiement, formation de file, décision explicite de libération des retardataires, rentrée et reprise.
- Le plan doit correspondre exactement au calendrier Safety Car statique fourni à V91, du tour de déploiement au tour précédant la reprise.
- `run_controlled_race_v98` exécute V91 puis appelle `RaceControlSessionV91` sur les snapshots authentiques de 18 voitures.
- Les événements et les trames V87 sont conservés dans `ControlledRaceResultV98`.
- Sans plan Safety Car, la couche retourne le résultat V91 sans ajouter d'événement.
- Les validations refusent les tours incohérents, les plans non ordonnés et les calendriers physiques incompatibles.

## Limites non masquées
Les transitions de contrôle sont enregistrées après la simulation V91. Elles ne déclenchent pas une intervention en direct dans la boucle physique. La neutralisation physique reste pilotée par `RaceConfigV91.safety_car_laps`. Il n'y a ni VSC, ni géométrie, ni compression spatiale, ni procédure de dépassement ou règle sportive nouvelle.

## Tests
`test_f1_safety_car_orchestration_v98.py` couvre le parcours sans Safety Car, le cycle complet, les deux choix explicites de libération et le rejet des plans incohérents. La régression historique V86–V97 reste inchangée et est exécutée avec ces tests dans GitHub Actions.

## Gouvernance
Aucune règle sportive, valeur validée, note, pondération ou coefficient n'est modifié. Les versions historiques sont conservées. La prochaine étape est un point d'injection dans la boucle de simulation V91, dans une nouvelle version additive, avant tout raccordement de saison V97.
