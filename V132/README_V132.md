# V132 — générateur détaillé par 1 350 portions

V132 ajoute l'import du classeur source `Geometrie_portions_F1_v2_audit_et_segments.xlsx` :
18 circuits, 1 350 portions successives, avec catégorie géométrique, longueur, rayon estimé et points source début/fin.

## Calcul de temps
- Les distances exactes par portion sont regroupées selon les quatre catégories exclusives : lente, moyenne, rapide, ligne droite.
- Les vitesses par catégorie sont reprises sans modification des références provisoires V0 Australie/Zandvoort : 139,15 / 220,0 / 279,8 / 319,4 km/h.
- Temps brut d'une portion = longueur / vitesse de sa catégorie. Les temps sont ensuite normalisés par circuit pour totaliser exactement l'ancre de qualification approuvée − 1,000 s.
- Les rayons sont conservés dans la source, mais aucune relation rayon-vitesse n'est inventée sans calibration validée.
- Freinage et traction restent des expositions superposées, jamais des portions supplémentaires.
- V120 est appliqué séparément, sans changement des gains moteur/châssis.

## Réserves qualité
- Abu Dhabi : longueur de centreline +5,029 % vs référence GeoJSON ; ne pas considérer la géométrie comme validée.
- Zandvoort : +1,35 % ; variante de tracé à contrôler.
- Imola : GeoJSON grossier, seulement 84 points et 14 portions ; absence de portions lentes dans le fichier, ce qui doit rester visible.
- Les catégories géométriques utilisent des seuils de rayon provisoires et ne sont pas des vitesses mesurées.

## Couverture
La matrice couvre les 18 circuits et dispose de 18 chronos de base : 16 références 2024, Hockenheim ancré au meilleur Q2 officiel 2018 (72,152 s) et Nürburgring au meilleur Q2 officiel 2020 (85,390 s). Les temps sont normalisés selon la même méthode et l'offset de −1,000 s.

## Tests
`python -m pytest -q V132/test_f1_detailed_portion_chrono_v132.py`


## Intégration complète du calendrier — V269

La matrice détaillée conserve maintenant les 18 GP dans leur ordre officiel et
les 1 350 portions. Hockenheim (74 portions) et Nürburgring (82 portions) disposent chacun d'une ancre Q2 officielle, d'un chrono de base réparti sur les quatre catégories et d'un chrono après correction voiture V120 pour chacune des six écuries. Les 108 cellules équipe/circuit sont donc calculables. Les sources historiques restent limitées à l'ancre de chrono du circuit ; elles ne modifient ni les coefficients ni les performances relatives des pilotes ou des équipes.
