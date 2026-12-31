# V295 — pluie procédurale sur le championnat complet

V295 relie la météo générée V292 à la physique pluie V294 sur les 18 Grands Prix, puis conserve la classification V95 et le cumul championnat V96.

## Contrat
- Entrée : les 18 plans GrandPrixPlanV103 construits par le contrat V117/V119.
- Pour chaque GP, V292 génère une timeline déterministe avec le nom du circuit, la distance et la seed du plan.
- Le paramètre rain_override permet de laisser V292 décider selon son profil, de forcer la pluie pour un scénario, ou de forcer le sec.
- Pour chaque GP réellement pluvieux, le caller doit fournir explicitement rain_intensity_by_gp[gp] dans [0, 1]. Aucune intensité n'est inventée ou déduite de l'humidité de piste.
- V295 transforme le planning en RainEnabledRaceConfigV294, puis réutilise la course V103/V102/V101/V91 et la physique V40.
- Les classements sont cumulés avec le barème V95 et le championnat V96, sans modification de points ni départage.

## Préservation des décisions
Les plans d'entrée, températures explicites, composés slicks, arrêts, Safety Car, seeds, pilotes et équipes sont conservés. V295 ne modifie aucun coefficient V40, aucune règle V91/V94/V95/V96, ni les fenêtres pneus V255. Les deux circuits allemands sont traités séparément par leurs profils V292 distincts.

## Limites
- V295 exécute et classe les 18 GP avec pluie active, mais n'ajoute pas encore les composés intermédiaires/pluie ni la stratégie automatique de changement de pneus.
- Le contrat de dashboard/export du runner historique V110 n'est pas remplacé ici : V295 fournit le résultat championnat et le rapport météo structurés. Le raccord final au lancement UI/export V119 reste une étape séparée.
- Les températures de piste et d'air restent les champs statiques explicites des plans d'entrée ; les variations tour par tour de V292 sont consignées, mais ne sont pas injectées dans V40. La pluie tour par tour, elle, est transmise à V40.
- Aucun service météo externe, réseau ou service payant n'est requis.

## Tests
python -m pytest -q V295/test_season_rain_integration_v295.py
