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
La matrice couvre les 18 circuits. Seize disposent d'une ancre qualification 2024 ; Hockenheim et Nürburgring sont intégrés géométriquement, mais n'ont pas de chrono de qualification 2024 dans le référentiel : aucune ancre n'est fabriquée.

## Tests
`python -m pytest -q V132/test_f1_detailed_portion_chrono_v132.py`


## Intégration complète du calendrier — V269

La matrice détaillée conserve maintenant les 18 GP dans leur ordre officiel et
les 1 350 portions. Les 16 circuits disposant d'une ancre 2024 conservent leur
chrono calculé selon la méthode existante. Hockenheim (74 portions) et
Nürburgring (82 portions) sont intégrés à la matrice géométrique et aux lignes
des six écuries, mais leur chrono de base et le chrono après voiture restent
explicitement nuls/en attente.

Les 12 cellules écurie/circuit correspondantes conservent les gains moteur et
châssis V120, sans calculer de temps final. Les références de qualification
historiques 2019/2020 restent informatives et ne sont pas utilisées comme
calibration physique. Aucun chrono manquant n'est extrapolé ou inventé.
