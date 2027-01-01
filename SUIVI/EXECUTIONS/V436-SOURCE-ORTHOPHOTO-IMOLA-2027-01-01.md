# V436 — Source orthophoto régionale pour les bords de piste Imola — 2027-01-01

## Découverte de source
La Région Emilia-Romagna publie une campagne de photogrammétrie 2022/23 couvrant explicitement les zones urbaines d'Imola et Faenza (vol de mars 2022 pour Imola).
- Ortho RGB : résolution au sol 20 cm.
- Imagerie photogrammétrique : résolution déclarée 15 cm à la prise de vue.
- Précision planimétrique attendue du relevé : ±30 cm (1σ).
- Services WMS RGB et NIR publiés ; le portail indique également un DTM LiDAR 0,5 m.
- Licence indiquée pour les jeux de données : CC BY 4.0.
- Page officielle : https://geoportale.regione.emilia-romagna.it/approfondimenti/prodotti-lidar-e-ortofoto
- Service WMS RGB : https://servizigis.regione.emilia-romagna.it/wms/rer2022_rgb
- Service WMS NIR : https://servizigis.regione.emilia-romagna.it/wms/rer2022_nir

## Pertinence
C'est la meilleure piste identifiée à ce stade pour tracer les limites d'asphalte et les bords de chaussée d'Imola : l'orthophoto à 20 cm est nettement plus adaptée à la délimitation visuelle de l'asphalte que les murs/clôtures OSM. La source est régionale et documente la précision de la campagne.

## Limite actuelle de cette exécution
Les endpoints WMS n'ont pas répondu via les moyens de récupération disponibles dans cette session. Aucun raster géoréférencé ni tuile d'orthophoto n'a donc été téléchargé ou inspecté. Il serait incorrect de prétendre que les bords gauche/droit ont été tracés.

## Travail restant
1. Obtenir l'orthophoto RGB géoréférencée couvrant toute l'emprise du circuit, par WMS GetMap, téléchargement régional ou service cartographique compatible.
2. Contrôler sa date et son emprise sur toute la boucle.
3. Tracer les deux limites d'asphalte, distinguer kerbs / peinture / runoff, et densifier les profils station-wise.
4. Comparer les bords extraits avec le centreline V434 et avec les éléments OSM V435.
5. Contrôler manuellement les zones ambiguës (arbres, ombres, stands, raccord pitlane).
6. Seulement après cela calculer largeur locale, intérieur/extérieur disponible, et tester les duels deux voitures.

## Sources
- Région Emilia-Romagna, page officielle « RER2022: il progetto pilota di rilievo LiDAR-fotogrammetrico » (mise à jour 13 août 2026).
- Métadonnées officielles : orthophoto 20 cm, DTM 0,5 m, licences CC BY 4.0.

## Statut
Source candidate prioritaire identifiée ; données raster non encore acquises. Pas de bords certifiés, pas de largeur, pas de validation de latéralité. Avancement global maintenu à 87 %.
