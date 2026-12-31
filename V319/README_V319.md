# V319 — raccord au tableau de course

V319 fournit l'adaptateur qui applique le delta par tour calculé par la calibration figée V318 au champ `base_lap_time_s` de chacun des 18 véhicules préparés. Le calcul inclut les six caractéristiques chronométriques et l'affinité pilote-circuit V316 ; les réflexes restent exclus. L'application se fait une seule fois à la base du temps au tour.

V319 est un adaptateur explicite : l'orchestrateur de course doit l'appeler au moment où les 18 véhicules sont préparés. Le module ne modifie pas silencieusement les versions antérieures V314 ni les anciennes courses archivées.

Tests :
```bash
python -m unittest V318.test_driver_chronometry_frozen_v318 V319.test_frozen_driver_grid_bridge_v319 -v
```
