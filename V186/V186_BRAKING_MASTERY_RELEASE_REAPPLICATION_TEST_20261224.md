# V186 — Test ciblé relâchement / ré-appui pendant freinage — 24 décembre 2026

## Méthode

Relecture des 18 tours bruts déjà archivés, avec les mêmes 112 épisodes frein actif obtenus par segmentation temporelle (brake >= 50, coupure au relâchement et aux trous >0,75 s). Pour chaque épisode, analyse du canal throttle sur les mêmes échantillons, sans interpolation.

Indicateurs descriptifs :
- part des échantillons de l'épisode avec throttle >5 % ;
- transition throttle <=5 % vers >5 % pendant un épisode frein actif (ré-appui candidat).

## Résultats

| Circuit | Tours | Épisodes frein | Ré-appuis candidats | Médiane du chevauchement frein/gaz par tour |
|---|---:|---:|---:|---:|
| Bahreïn | 6 | 42 | 2 | 7,14 % |
| Silverstone | 6 | 30 | 1 | 0 % |
| Spa | 6 | 40 | 5 | 9,09 % |
| **Total** | **18** | **112** | **8** | — |

La majorité des tours ne présente aucun ré-appui détecté à l'intérieur des épisodes retenus. Quelques chevauchements existent, mais ils sont concentrés sur un petit nombre de tours.

## Interprétation

Ce test confirme que le canal throttle est techniquement exploitable en parallèle du frein binaire, mais il ne permet pas de définir une note de maîtrise :
- les événements sont trop peu nombreux pour caractériser une tendance robuste ;
- le chevauchement frein/gaz peut être volontaire et dépendre du virage, de la trajectoire, de la voiture et de la stratégie ;
- l'échantillonnage et les seuils binaires ne permettent pas de distinguer finement un dosage maîtrisé d'une correction ;
- sans position GPS fiable associée à chaque échantillon de ces 18 fenêtres, les événements ne sont pas homologués par virage ;
- les données sont celles de pilotes OpenF1 2024, pas le roster des 18 pilotes du jeu.

## Verdict

Le proxy relâchement/ré-appui ne démontre pas une mesure de maîtrise indépendante et reproductible. Il reste descriptif uniquement. **Critère 2 : NON VALIDÉ et aucune conversion chronométrique autorisée.**

Les coefficients V4, notes des pilotes du jeu, performance freinage n°1, règles pneus/trafic et paramètres gelés restent inchangés.

## Conclusion opérationnelle

Les trois voies testées avec cette source — progressivité analogique (signal quasi binaire), jerk (classement sensible au lissage), ré-appui/chevauchement (événements trop rares et non homologués spatialement) — ne fournissent pas aujourd'hui de mesure assez fiable. Ne pas fabriquer un score pour remplir le critère. Une validation future nécessitera une télémétrie plus fine ou une méthode de comparaison par zones de freinage précisément homologuées et contrôlées.
