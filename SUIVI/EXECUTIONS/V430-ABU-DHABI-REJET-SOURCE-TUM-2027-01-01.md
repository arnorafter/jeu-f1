# V430 — Abu Dhabi : rejet de la source TUM obsolète — 1 janvier 2027

## Décision
Le fichier `TUMFTM/racetrack-database/tracks/YasMarina.csv` ne représente pas la configuration F1 actuelle de Yas Marina. Il correspond à l'ancienne configuration 2009–2020 et ses largeurs gauche/droite sont donc formellement refusées pour V406.

## Mesures reproductibles
- Référence FIA 2025 : 5 281 m, 16 virages, configuration 2021-onward.
- V406 GeoJSON : 133 points, longueur recalculée 5 292,75 m, écart de longueur +11,75 m (+0,223 %) par rapport à la référence FIA. Centreline candidate seulement.
- TUM YasMarina.csv : 1 110 points, longueur fermée recalculée 5 546,57 m, écart +265,57 m (+5,029 %) par rapport à la longueur FIA actuelle.
- Meilleur recalage circulaire de similarité (rotation, translation, échelle, décalage cyclique et sens) : RMS 23,83 m ; échelle 1,02844. Résidu trop élevé et longueur incompatible.
- La carte de course Asian Le Mans 2021 conserve l'ancienne longueur complète 5 554 m ; la communication officielle Yas Marina de novembre 2021 confirme la reconfiguration à 5,28 km et 16 virages.

## Conséquences
- Les largeurs TUM ne doivent pas être transférées, rééchantillonnées ou projetées sur le centreline V406.
- Le chiffre global de référence 12 m ne remplace pas un profil local gauche/droite par station.
- V406 reste un centreline candidat pour les essais géométriques synthétiques. Les marges aux bords de piste restent inconnues.
- Aucun changement des géométries moteur, règles sportives, priorité, responsabilité, incidents, pénalités ou Safety Car.
- Aucune deuxième fenêtre de virage n'est promue : l'audit V428/V429 reste inchangé et fail-closed.

## Implémentation
- `V430/yas_marina_source_rejection_v430.json` : décision et mesures documentées.
- `V430/test_yas_marina_source_rejection_v430.py` : tests de rejet de source et maintien du statut sans profil local.
- Workflow V428 étendu pour exécuter V430 et compiler V430.

## CI
[GitHub Actions run 53137471382](https://github.com/arnorafter/jeu-f1/actions/runs/53137471382) — **success**.
- V428 : réussi.
- V429 : réussi.
- V430 : réussi.
- Régressions V415/V413/V404 : réussies.
- Compilation V393/V404/V413/V415/V428/V429/V430 : réussie.

## Sources
- FIA 2025 Yas Marina circuit map : https://www.fia.com/system/files/decision-document/2025_yas_marina_event_-_circuit_map_-_yas_marina_2025.pdf#page=2
- Yas Marina official 2021 layout-reveal : https://www.yasmarinacircuit.com/en/w/track-reveal-1
- TUMFTM dataset README (source methodology and warning that quality varies): https://github.com/TUMFTM/racetrack-database
- 2021 Asian Le Mans map showing previous 5.554 km configuration: https://resultscdn.getraceresults.com/2021/Asian%20Le%20Mans%20Series/4H%20of%20Abu%20Dhabi%20Race%203%20and%20Race%204%20-%20Asian%20Le%20Mans%20Series%202020-2021/Noticeboard/Circuit%20Map.pdf#page=1

Avancement global maintenu à 87 % (delta fonctionnel global +0 point). PR #243 reste draft ; aucun merge ni déploiement.
