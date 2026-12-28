# V292 — estimation empirique exploratoire des pertes aux stands

V292 ajoute un diagnostic par arrêt qui rapproche le tour d'entrée et le tour de sortie des tours propres du même pilote immédiatement avant et après l'arrêt.

## Calcul exploratoire

Pour chaque arrêt :
- tour d'entrée : tour indiqué par l'événement OpenF1 `pit.lap_number` ;
- tour de sortie : tour suivant, accepté uniquement si `is_pit_out_lap=true` ;
- référence avant : médiane des tours propres n-3 à n-1 (au moins deux) ;
- référence après : médiane des tours propres n+2 à n+4 (au moins deux) ;
- excès des deux tours = (inlap - référence avant) + (outlap - référence après) ;
- candidat net = excès des deux tours - `stop_duration`, seulement lorsque cette durée est disponible.

## Limites importantes

Ce résultat est **exploratoire et non approuvé pour V91**. Les temps des tours de référence peuvent être biaisés par le trafic, l'âge et le composé des pneus, le carburant, la météo, les drapeaux et les phases Safety Car. Le rapport conserve les mesures par arrêt et les nombres d'échantillons pour permettre un audit. Il ne modifie ni V91, ni V264, ni aucun coefficient sportif.

Hockenheim 2019 et Nürburgring 2020 ne disposent pas de `stop_duration` dans les données OpenF1. V292 ne fabrique donc pas le temps immobilisé : ces deux manches ne produisent qu'un excès brut, non comparable au candidat net des autres manches.

## Exécution

```bash
python -m pytest -q V292/test_empirical_pit_loss_candidate_v292.py
python -m V292.collect_empirical_pit_loss_candidates_v292
```

Le workflow GitHub Actions `V292 empirical pit loss candidate audit` collecte les 18 manches et publie le JSON brut en artefact. Aucun résultat n'est automatiquement injecté dans V264.


## Résultat de collecte du 28 décembre 2026

Le workflow [52346929393](https://github.com/arnorafter/jeu-f1/actions/runs/52346929393) a réussi pour les 18 manches : 16 GP disposent de candidats nets exploratoires issus d'OpenF1 ; Hockenheim 2019 et Nürburgring 2020 disposent de 38 et 23 paires de tours respectivement, mais seulement d'un excès brut incluant l'immobilisation. Les médianes brutes sont 22,264 s et 24,850 s. Le rapport complet est conservé dans l'artefact du workflow (SHA-256 `522f75f0403185624baec44c33e1a297ab75d131a0b1ed40f00bfa75a4c80081`).

Le flux Jolpica pagine les chronos par échantillons de 100 et applique un délai/retry HTTP 429. Les deux manches allemandes sont épinglées séparément dans `historical_gross_only_pit_loss_v292.json`. **Aucune de ces deux durées brutes n'est utilisable comme perte nette V91.**
