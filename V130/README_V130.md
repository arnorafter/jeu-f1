# V130 — chrono de base par portions + correction voiture V120

V130 est additif : il ne modifie ni V120 ni les coefficients moteur/châssis figés.

## Calcul
- Le chrono de base neutre est ancré à **meilleur tour de qualification de référence du GP − 1,000 s** : références 2024 pour 16 circuits, Q2 historique 2018 pour Hockenheim et Q2 historique 2020 pour Nürburgring. L'offset de −1,000 s reste identique pour les 18 manches.
- Le tour est ventilé en quatre portions physiques exclusives : ligne droite, virages rapides, moyens et lents.
- Les temps relatifs des portions sont répartis à partir des distances de géométrie et de vitesses de référence provisoires issues des deux profils GPS V0 (Australie/Zandvoort), puis normalisés pour que leur somme soit exactement le chrono de base. Cette ventilation ne change donc jamais l'ancre totale.
- Freinage et traction restent des expositions superposées, pas des portions ajoutées une seconde fois.
- La correction moteur/châssis est appliquée séparément et exclusivement par V120 : chrono après voiture = chrono de base − gain V120. Les constantes 0,04 s/point moteur et 0,02 s/point châssis ne sont pas modifiées.
- Réglages et pilote ne sont pas encore appliqués par V130 : ils restent des couches distinctes.

## Couverture
Les 18 circuits disposent d'une ancre explicite : 16 références de qualification 2024, Hockenheim Q2 2018 et Nürburgring Q2 2020. Les deux circuits allemands sont calculés selon la même règle d'ancrage et conservent leur année/source historique ; aucune valeur n'est inventée.

## Réserve méthodologique
La ventilation par portions est un premier modèle déterministe : ses vitesses de répartition viennent du prototype GPS à deux circuits et sont marquées provisoires. Elle ne modifie pas le chrono total ancré. La calibration physique détaillée des temps par portion devra être vérifiée sur les données GPS déjà collectées avant de considérer les temps de portion comme une mesure physique. Les anciens coefficients exploratoires s/point du V0/V1 ne sont pas repris, car ils seraient redondants avec la correction voiture V120 et n'ont jamais été validés.

## Tests
`python -m pytest -q V130/test_f1_circuit_base_chrono_v130.py`


## Addendum calendrier allemand — 28 décembre 2026

Le référentiel de code actuel `base_chrono_reference_v130.json` contient bien 18 ancres, dans le calendrier V114 : les 16 références de 2024, Hockenheim (Q2 2018) et Nürburgring (Q2 2020). Les deux circuits allemands sont donc intégrés au même calcul de chrono de base, avec leur provenance historique explicitement conservée. Ils ne sont pas présentés comme des résultats 2024. L'offset voiture parfaite de −1,000 s reste inchangé. Aucune Q3 n'est utilisée.
