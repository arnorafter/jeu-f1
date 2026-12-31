# V363 — audit de densité d'échantillonnage des géométries

Date : 31/12/2026  
Base : V362 fusionnée, commit `869f8c37568851890a01596002c25c215ba96b56`.

## Constat sur les six ajouts V361

Les cinq tracés issus de TUMFTM présentent une médiane d'environ 5 m entre points consécutifs et un 95e percentile proche de 5,0 m. Imola, issue d'un GeoJSON distinct, présente 84 points, une médiane de 23,85 m, un 95e percentile de 213,71 m et un segment maximal de 427,28 m. Son tracé est donc beaucoup moins densément échantillonné et ne doit pas être considéré comme prêt pour une simulation géométrique détaillée.

| GP | Points | Médiane segment (m) | P95 (m) | Max (m) | Largeurs |
|---|---:|---:|---:|---:|---|
| Hockenheim | 914 | 5,00 | 5,04 | 5,22 | disponibles |
| Nürburgring | 1 029 | 5,00 | 5,03 | 5,12 | disponibles |
| Bahreïn | 1 082 | 5,00 | 5,02 | 5,24 | disponibles |
| Silverstone | 1 178 | 5,00 | 5,02 | 5,16 | disponibles |
| Belgique / Spa | 1 401 | 5,00 | 5,02 | 5,23 | disponibles |
| Imola | 84 | 23,85 | 213,71 | 427,28 | absentes |

## Décision technique

- V363 ajoute un contrôle générique de densité : P95 > 25 m ou segment maximal > 50 m entraîne `REVIEW_REQUIRED`.
- Ces seuils sont des garde-fous de qualité d'échantillonnage, pas des critères FIA ni une certification topographique.
- Aucune interpolation, resampling, correction de tracé ou largeur n'est inventée.
- V361 reste intact : Imola est conservé comme source brute mais explicitement signalé comme insuffisant pour les usages exigeant une géométrie fine.
- Aucune modification de V115, des chronos, des coefficients, des règles, de la physique ou du Safety Car.

## Portée

Les longueurs de segments sont calculées dans les coordonnées métriques fournies par les sources. Ce contrôle ne valide ni la précision géographique absolue, ni la position par rapport au tracé actuel, ni la conformité du circuit.
