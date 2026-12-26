# Couverture des 18 circuits — tâche 56

Dernière vérification : 26 décembre 2026. Aucun des 18 circuits validés du jeu n'est supprimé ou remplacé.

| # | Circuit du jeu | Source réellement collectée | Granularité disponible |
|---:|---|---|---|
| 1 | Bahreïn — Sakhir | OpenF1, course 2024 | Candidats + position, localisation et car_data synchronisés |
| 2 | Chine — Shanghai | OpenF1, course 2024 | Candidats + position, localisation et car_data synchronisés |
| 3 | Japon — Suzuka | OpenF1, course 2024 | Candidats + position, localisation et car_data synchronisés |
| 4 | Australie — Albert Park | OpenF1, course 2024 | Candidats + position, localisation et car_data synchronisés |
| 5 | Canada — Montréal | OpenF1, course 2024 | Candidats + position, localisation et car_data synchronisés |
| 6 | Espagne — Barcelone-Catalogne | OpenF1, course 2024 | Candidats + position, localisation et car_data synchronisés |
| 7 | Autriche — Red Bull Ring | OpenF1, course 2024 | Candidats + position, localisation et car_data synchronisés |
| 8 | Grande-Bretagne — Silverstone | OpenF1, course 2024 | Candidats + position, localisation et car_data synchronisés |
| 9 | Belgique — Spa-Francorchamps | OpenF1, course 2024 | Candidats + position, localisation et car_data synchronisés |
| 10 | Pays-Bas — Zandvoort | OpenF1, course 2024 | Candidats + position, localisation et car_data synchronisés |
| 11 | Italie — Monza | OpenF1, course 2024 | Candidats + position, localisation et car_data synchronisés |
| 12 | Italie — Imola | OpenF1, course 2024 | Candidats + position, localisation et car_data synchronisés |
| 13 | États-Unis — Austin | OpenF1, course 2024 | Candidats + position, localisation et car_data synchronisés |
| 14 | Mexique — Hermanos Rodríguez | OpenF1, course 2024 | Candidats + position, localisation et car_data synchronisés |
| 15 | Brésil — Interlagos | OpenF1, course 2024 | Candidats + position, localisation et car_data synchronisés |
| 16 | Abu Dhabi — Yas Marina | OpenF1, course 2024 | Candidats + position, localisation et car_data synchronisés |
| 17 | Allemagne — Hockenheimring | Jolpica, Grand Prix d'Allemagne 2019 | Positions et temps au tour par fin de tour + arrêts |
| 18 | Allemagne — Nürburgring | Jolpica, Grand Prix de l'Eifel 2020 | Positions et temps au tour par fin de tour + arrêts |

## Résultats vérifiés

### OpenF1 / V190
- Workflow : [51921943826](https://github.com/arnorafter/jeu-f1/actions/runs/51921943826), succès.
- 6 tests unitaires réussis.
- 16 sessions de course, 48 événements candidats échantillonnés (3 par circuit).
- 2 150 échantillons location et 2 158 échantillons car_data.
- Inspection de l'artefact : les 48 candidats disposent des deux pilotes dans les flux position, location et car_data.
- Artefact : [17902446818](https://github.com/arnorafter/jeu-f1/actions/runs/51921943826/artifacts/17902446818).

### Jolpica / V191
- Workflow : [51923414425](https://github.com/arnorafter/jeu-f1/actions/runs/51923414425), succès, 8 tests réussis.
- Hockenheim : 73 tours, 78 arrêts, 100 changements d'ordre candidats extraits.
- Nürburgring : 68 tours, 33 arrêts, 100 changements d'ordre candidats extraits.
- Artefact : [17902333794](https://github.com/arnorafter/jeu-f1/actions/runs/51923414425/artifacts/17902333794).

## Interprétation et limites

**18/18 circuits sont représentés par au moins une source historique**, mais les niveaux de données ne sont pas identiques. OpenF1 fournit des flux position/localisation/car_data sur les 16 courses 2024 correspondantes. Pour Hockenheim et Nürburgring, Jolpica fournit uniquement les positions et temps au tour à la fin de chaque tour, plus les arrêts.

Aucun changement de position n'est automatiquement qualifié de dépassement en piste. Les changements peuvent être dus aux arrêts, abandons, pénalités ou à d'autres événements. Les données Jolpica ne contiennent ni GPS, ni vitesse instantanée, ni placement latéral. La géométrie des dépassements et les 18 fenêtres V92 ne sont donc pas validées empiriquement.

Cette table garantit qu'aucun circuit n'est oublié dans le périmètre ; elle ne prétend pas que la calibration physique de la tâche 56 est terminée.


## Actualisation V192 / V193 — 26 décembre 2026

- V192, run [51929022085](https://github.com/arnorafter/jeu-f1/actions/runs/51929022085), artefact [17905391329](https://github.com/arnorafter/jeu-f1/actions/runs/51929022085/artifacts/17905391329) : 48 candidats sur 16 sessions OpenF1, 43 paires de tours complets exploitables, 5 sans correspondance (Japon 3, Brésil 2), 33 331 échantillons GPS et 331 échantillons position. Hockenheim et Nürburgring restent représentés dans les 18 cibles, sans séance OpenF1 2024.
- V193, run [51930959778](https://github.com/arnorafter/jeu-f1/actions/runs/51930959778), artefact [17905611578](https://github.com/arnorafter/jeu-f1/actions/runs/51930959778/artifacts/17905611578) : 12 géométries V141 disponibles, 11 circuits avec tours GPS appariés et géométrie, 52 alignements de tours pilote. Le Japon a une géométrie mais aucun tour apparié. Bahreïn, Grande-Bretagne, Belgique et Imola ont des tours GPS mais pas de centerline V141. Hockenheim et Nürburgring n'ont ni séance OpenF1 2024 ni centerline V141.
- Les 52 alignements restent DIAGNOSTIC_ONLY ; RMSE médiane 4,136 m, maximum 9,600 m. Aucun dépassement n'est confirmé et aucun des 18 circuits n'est retiré du périmètre.
- La présence d'une ligne de couverture ne signifie pas que le circuit est calibré ou que la tâche 56 est terminée.


## Actualisation V194 / V195 — 26 décembre 2026

- V194, run [51931731435](https://github.com/arnorafter/jeu-f1/actions/runs/51931731435), artefact [17905727310](https://github.com/arnorafter/jeu-f1/actions/runs/51931731435/artifacts/17905727310) : 31 écarts longitudinaux comparés à l'heure des candidats ; 12 événements sans géométrie et 5 sans tour apparié. Les 31 paires utilisent un horodatage commun exact.
- V195, run [51932125806](https://github.com/arnorafter/jeu-f1/actions/runs/51932125806), artefact [17905412907](https://github.com/arnorafter/jeu-f1/actions/runs/51932125806/artifacts/17905412907) : 31 candidats encadrés par des échantillons communs avant/après ; 30 sans changement de signe, 1 positif vers négatif, 0 négatif vers positif. Aucun dépassement confirmé.
- Ces résultats restent longitudinaux et diagnostiques ; ils ne renseignent pas la position latérale. La tâche 56 n'est pas terminée.


## Actualisation V196 / V197 — 26 décembre 2026

- V196, run [51932792219](https://github.com/arnorafter/jeu-f1/actions/runs/51932792219), artefact [17905852727](https://github.com/arnorafter/jeu-f1/actions/runs/51932792219/artifacts/17905852727) : 48 candidats joints au contexte stands/Race Control ; arrêts et messages sont conservés avec offsets temporels exacts, sans seuil de proximité.
- V197, run [51933177372](https://github.com/arnorafter/jeu-f1/actions/runs/51933177372), artefact [17906073910](https://github.com/arnorafter/jeu-f1/actions/runs/51933177372/artifacts/17906073910) : 48/48 snapshots de position communs au timestamp candidat ; 7 ont un snapshot commun suivant, avec 5 inversions de rang et 2 rangs inchangés. 41 n'ont pas de snapshot postérieur commun dans la capture.
- Le recoupement GPS/positions donne 1 concordance, 2 désaccords et 2 événements non comparables. Aucun dépassement confirmé ; aucun des 18 circuits n'est retiré du périmètre.


## V198 post-fusion — 26 décembre 2026

- PR [#59](https://github.com/arnorafter/jeu-f1/pull/59) fusionnée sur main, commit c270f726d00c14ae012e613cbea3133cd099d66e.
- Régression V86 post-fusion [run 51934165374](https://github.com/arnorafter/jeu-f1/actions/runs/51934165374) : succès, 337 passed / 1 skipped. Artefact [17906678026](https://github.com/arnorafter/jeu-f1/actions/runs/51934165374/artifacts/17906678026).
- 48 snapshots exacts au timestamp candidat ; 35 comparaisons GPS/rang, 23 accords et 12 désaccords. Ces résultats restent diagnostiques ; aucun dépassement n'est confirmé.
