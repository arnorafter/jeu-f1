# V130 — chrono de base par portions + correction voiture V120

V130 est additif : il ne modifie ni V120 ni les coefficients moteur/châssis figés.

## Calcul
- Le chrono de base de la voiture parfaite est ancré au meilleur temps de référence de qualification disponible − 1,000 s, principe conservé du classeur exploratoire V0. Pour Hockenheim et Nürburgring, l'ancre est le meilleur temps Q2 officiel de leur dernière présence au calendrier : 2019 et 2020.
- Le tour est ventilé en quatre portions physiques exclusives : ligne droite, virages rapides, moyens et lents.
- Les temps relatifs des portions sont répartis à partir des distances de géométrie et de vitesses de référence provisoires issues des deux profils GPS V0 (Australie/Zandvoort), puis normalisés pour que leur somme soit exactement le chrono de base. Cette ventilation ne change donc jamais l'ancre totale.
- Freinage et traction restent des expositions superposées, pas des portions ajoutées une seconde fois.
- La correction moteur/châssis est appliquée séparément et exclusivement par V120 : chrono après voiture = chrono de base − gain V120. Les constantes 0,04 s/point moteur et 0,02 s/point châssis ne sont pas modifiées.
- Réglages et pilote ne sont pas encore appliqués par V130 : ils restent des couches distinctes.

## Couverture
Les 18 circuits disposent d'une ancre : 16 références 2024, Hockenheim (Q2 2019, 1:12.149, Hamilton) et Nürburgring (Q2 2020, 1:25.390, Hamilton). Les deux ancres complémentaires proviennent des résultats officiels F1. Aucun temps issu d'une autre phase de qualification n'est utilisé pour ces deux circuits.

## Réserve méthodologique
La ventilation par portions est un premier modèle déterministe : ses vitesses de répartition viennent du prototype GPS à deux circuits et sont marquées provisoires. Elle ne modifie pas le chrono total ancré. La calibration physique détaillée des temps par portion devra être vérifiée sur les données GPS déjà collectées avant de considérer les temps de portion comme une mesure physique. Les anciens coefficients exploratoires s/point du V0/V1 ne sont pas repris, car ils seraient redondants avec la correction voiture V120 et n'ont jamais été validés.

## Tests
`python -m pytest -q V130/test_f1_circuit_base_chrono_v130.py`


## Ancres allemandes ajoutées — V270
- Hockenheim : Q2 du Grand Prix d'Allemagne 2019, 72,149 s, Lewis Hamilton. [Résultats officiels F1](https://www.formula1.com/en/results/2019/races/1010/germany/qualifying).
- Nürburgring : Q2 du Grand Prix de l'Eifel 2020, 85,390 s, Lewis Hamilton. [Résultats officiels F1](https://www.formula1.com/en/results/2020/races/1055/germany/qualifying).
- Pour chacun : chrono parfait = ancre Q2 − 1,000 s ; les quatre catégories de portions sont ensuite normalisées sur ce total. Les sources, saisons et phases sont conservées dans la réponse API.
