# V291 — qualification sémantique des durées de voie des stands

## Objectif

Préparer une source historique pour le champ V264 `pit_lane_loss_s` sans confondre :
1. le temps total passé entre l'entrée et la sortie de la voie des stands ;
2. le temps d'immobilisation au stand ;
3. la perte nette par rapport à un passage équivalent sur la piste ;
4. le changement de pneus, déjà simulé séparément par V91.

## Contrat moteur à respecter

Dans V91, chaque arrêt ajoute exactement :

`config.pit_lane_loss_s + pit.tyre_change_s`

Le champ `pit_lane_loss_s` est donc appliqué à chaque arrêt et ne doit pas inclure une seconde fois la durée de changement des pneus. Aucun champ de V91 n'est modifié dans cette version.

## Sources et limites constatées

- OpenF1 documente `lane_duration` comme le temps passé dans la voie des stands, et `stop_duration` comme le temps pendant lequel la voiture reste immobile. La documentation précise que `stop_duration` n'est disponible qu'à partir du Grand Prix des États-Unis 2024 ; elle ne permet donc pas de séparer directement l'immobilisation pour les références historiques 2019/2020. Source : https://openf1.org/docs/
- FastF1 fournit `PitInTime` et `PitOutTime`, correspondant aux instants d'entrée et de sortie des stands. La documentation précise que ces horodatages sont reconstruits à partir des données disponibles et que leur précision à la milliseconde n'est pas garantie. Sources : https://docs.fastf1.dev/data_reference/time_explanation.html et https://docs.fastf1.dev/api_reference/timing_data.html
- Le rapport FIA Hockenheim 2019 expose les colonnes STOP DURATION et TOTAL TIME. TOTAL TIME est un cumul de temps des arrêts pour le pilote ; il ne constitue pas à lui seul une perte nette par rapport au temps sur piste. Source : https://www.fia.com/sites/default/files/2019_11_ger_f1_r0_timing_racepitstopsummary_v01.pdf
- Paddockwise définit explicitement « Total in pit lane » comme la somme des arrêts, chacun mesuré de l'entrée à la sortie de la voie des stands. Cette durée est un temps passé dans la voie, pas directement la perte nette utilisée par le moteur. Source : https://paddockwise.com/en/races/2019/germany/pit-stops

## Décision de qualité des données

Aucune valeur OpenF1 `lane_duration`, FastF1 `PitOutTime - PitInTime`, FIA `STOP DURATION` ou Paddockwise « Total in pit lane » ne sera copiée directement dans V264 `pit_lane_loss_s`. Le moteur ajoute déjà séparément le changement de pneus ; une conversion non validée risquerait de le compter deux fois ou d'ajouter un temps absolu de voie plutôt qu'une perte nette.

La collecte doit conserver séparément, lorsqu'ils existent, les observations brutes :
- durée entrée-sortie de la voie ;
- durée d'immobilisation ;
- durée du changement de pneus si sourcée ;
- pilote, arrêt, GP, année, session et provenance.

Le calcul de perte nette par GP doit ensuite comparer le temps de traversée pit lane au temps de référence équivalent sur piste, avec une méthode documentée et des contrôles de qualité. Pour les saisons sans durée d'immobilisation distincte, la valeur doit rester non résolue tant qu'une méthode alternative vérifiable n'est pas établie.

## Couverture allemande obligatoire

- Hockenheim : German Grand Prix 2019.
- Nürburgring : Eifel Grand Prix 2020.

Ces deux références doivent être traitées comme les 16 autres GP, sans valeur de remplacement.

## Statut

V291 est une décision de contrat et de provenance, pas une livraison de données. Les 18 occurrences `pit_lane_loss_s` restent bloquantes dans V264. Aucune valeur n'est inventée et aucune règle physique n'est changée.

## Collecte réelle OpenF1 — 28 décembre 2026

Le workflow [V291 run 52336275140](https://github.com/arnorafter/jeu-f1/actions/runs/52336275140) a validé les tests et collecté 16/18 GP. L'artefact brut ID 18065684264 (SHA-256 7231a3351b7e95fe67ac5ae28a5acf7b3720ef77e0874cc525ef55408b1c73b7) a été téléchargé et contrôlé.

Pour les 16 éditions 2025/2026, le jeu de données versionné V291/pit_lane_transit_reference_v291.json conserve la médiane de lane_duration - stop_duration, avec le nombre d'arrêts observés. Les deux références allemandes restent sans transit isolé : OpenF1 ne fournit stop_duration qu'à partir du GP des États-Unis 2024. Les valeurs 2019/2020 ne sont pas remplacées par une estimation.

Ce jeu de données expose exclusivement pit_lane_transit_s. Cette mesure retire le temps d'immobilisation, mais reste un temps de transit absolu ; elle n'est pas la perte nette par rapport à un tour effectué sur la piste. Elle n'est donc jamais copiée dans V264 pit_lane_loss_s et ne modifie pas le contrat V91. Les 18 champs pit_lane_loss_s restent bloquants jusqu'à validation d'une formule de perte nette et d'une couverture des deux GP allemands.

## Complément historique FIA pour les deux GP allemands — 28 décembre 2026

Les rapports officiels FIA contiennent un champ DURATION par arrêt, mais pas de stop_duration séparé :
- Hockenheim 2019 : médiane des 73 durées FIA = 21.106 s. PDF : https://www.fia.com/sites/default/files/2019_11_ger_f1_r0_timing_racepitstopsummary_v01.pdf
- Nürburgring / Eifel 2020 : médiane des 33 durées FIA = 22.700 s. PDF : https://www.fia.com/sites/default/files/2020_11_ger_f1_r0_timing_racepitstopsummary_v01.pdf

La méthodologie publique des données de pit stop décrit ces durées officielles comme le temps total de l'entrée à la sortie de la voie, incluant la période stationnaire. La séparation du temps stationnaire n'est pas présente dans ces deux rapports. Source méthodologique : https://tracinginsights.com/stats/races/2020/11/eifel

Le référentiel distingue donc maintenant :
- 16 GP avec lane_duration, stop_duration et transit = lane_duration - stop_duration via OpenF1 ;
- Hockenheim et Nürburgring avec durée totale FIA uniquement, sans transit isolé.

Cela donne une durée totale de passage documentée pour les 18 GP, mais seulement 16 transits isolés. Aucune de ces mesures n'est automatiquement la perte nette du moteur. Les 18 champs V264 pit_lane_loss_s restent non résolus.

## V291-D — 18 durées totales, 16 transits isolés

La nouvelle collecte [run 52336979821](https://github.com/arnorafter/jeu-f1/actions/runs/52336979821) fournit désormais les deux types de mesures :
- 16 GP OpenF1 : médiane de lane_duration, médiane de stop_duration et médiane de lane_duration - stop_duration.
- Hockenheim 2019 : médiane FIA de 73 durées DURATION = 21.106 s.
- Nürburgring 2020 : médiane FIA de 33 durées DURATION = 22.700 s.

Les 18 GP disposent donc d'une durée totale de passage documentée ; seuls 16 ont une séparation transit / immobilisation. Le référentiel V291 distingue explicitement les statuts transit_available et total_only. Le compteur V264 reste à 18, car une durée totale ou un transit absolu ne constitue pas automatiquement une perte nette validée pour le contrat V91.

## Artefact de référence actualisé

Le jeu de données versionné est désormais rattaché à l'exécution [52337208323](https://github.com/arnorafter/jeu-f1/actions/runs/52337208323), success : artefact 18068081246, SHA-256 d3fbc7d4b8720d7a07a398fd11fc25686559c035b098d6bc32c15cf3d63259a5. Rapport contrôlé : 18/18 durées totales, 16/18 transits séparés, 2/18 durées totales seules. Les 18 valeurs restent des observations brutes et ne remplissent pas V264 pit_lane_loss_s.
