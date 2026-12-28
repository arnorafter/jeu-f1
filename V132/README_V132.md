# V132 — générateur détaillé par 1 350 portions

V132 ajoute l'import du classeur source `Geometrie_portions_F1_v2_audit_et_segments.xlsx` :
18 circuits, 1 350 portions successives, avec catégorie géométrique, longueur, rayon estimé et points source début/fin.

## Calcul de temps
- Les distances exactes par portion sont regroupées selon les quatre catégories exclusives : lente, moyenne, rapide, ligne droite.
- Les vitesses par catégorie sont reprises sans modification des références provisoires V0 Australie/Zandvoort : 139,15 / 220,0 / 279,8 / 319,4 km/h.
- Temps brut d'une portion = longueur / vitesse de sa catégorie. Les temps sont ensuite normalisés par circuit pour totaliser exactement le meilleur tour de qualification 2024 − 1,000 s.
- Les rayons sont conservés dans la source, mais aucune relation rayon-vitesse n'est inventée sans calibration validée.
- Freinage et traction restent des expositions superposées, jamais des portions supplémentaires.
- V120 est appliqué séparément, sans changement des gains moteur/châssis.

## Réserves qualité
- Abu Dhabi : longueur de centreline +5,029 % vs référence GeoJSON ; ne pas considérer la géométrie comme validée.
- Zandvoort : +1,35 % ; variante de tracé à contrôler.
- Imola : GeoJSON grossier, seulement 84 points et 14 portions ; absence de portions lentes dans le fichier, ce qui doit rester visible.
- Les catégories géométriques utilisent des seuils de rayon provisoires et ne sont pas des vitesses mesurées.

## Couverture
Les 18 circuits disposent d'une ancre : 16 références de qualification 2024, Hockenheim Q2 2018 et Nürburgring Q2 2020. Les deux circuits allemands sont inclus dans la matrice des 18 chronos sans être présentés comme des résultats 2024.

## Tests
`python -m pytest -q V132/test_f1_detailed_portion_chrono_v132.py`


## Addendum calendrier allemand — 28 décembre 2026

La version de code actuelle V132 appelle V130, dont le référentiel contient désormais les 18 ancres : les 16 circuits avec références 2024, Hockenheim (Q2 2018) et Nürburgring (Q2 2020). Les deux circuits allemands sont inclus dans la matrice des 18 chronos ; leurs années historiques et leur statut distinct des références 2024 sont conservés. Les vitesses de ventilation restent provisoires et aucune Q3 n'est utilisée.
