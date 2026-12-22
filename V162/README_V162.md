# V162 — génération de profils de vitesse depuis la géométrie

V162 transforme les lignes centrales TUMFTM V141 en profils longitudinaux
compatibles avec les entrées de V161. Il calcule la courbure locale de chaque
point, puis applique la relation cinématique :

`v_limite = sqrt(a_latérale / |courbure|)`

La limite est plafonnée par une vitesse maximale fournie explicitement.
Un filtre minimum local rend le profil conservateur autour des virages.

## Exécution

```bash
python -m V162.f1_geometry_speed_profile_v162 \
  V141/tumftm_track_centerlines_v141.json \
  V162/track_speed_profiles_modelled_v162.json \
  --lateral-accel 18.0 --max-speed 330
```

Les valeurs `18.0 m/s²` et `330 km/h` de cet exemple sont des hypothèses
de modélisation fournies par l'opérateur, pas des mesures F1 certifiées.
Elles ne sont pas codées comme paramètres par défaut.

## Statut et limites

- Provenance obligatoire : `MODELLED_GEOMETRY_NOT_EMPIRICAL`.
- Les 12 géométries importées sont exploitées sans créer de coordonnées.
- Aucun chrono, coefficient pilote, réglage, moteur ou règle sportive n'est modifié.
- Ce profil n'est pas une vitesse observée ni une calibration empirique.
- Le calcul ne modélise pas le banking, le dévers, le grip, les pneus, la météo,
  le trafic, le DRS, les collisions ou les trajectoires latérales.
- Les données télémétriques australiennes V145/V146 sont des tours de
  qualification : elles ne permettent pas de présenter les profils générés
  comme des limites universelles ou des données de course.

V162 rend possible un premier test longitudinal contrôlé sur les 12 circuits
géométriquement disponibles. Les autres circuits restent absents tant que
leurs lignes centrales ne sont pas ajoutées et auditées.
