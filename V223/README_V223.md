# V223 — profils de mouvement pour les 18 circuits

## Objectif
V223 exploite les données de circuits déjà présentes dans le dépôt au lieu de
bloquer le moteur sur les seules 12 lignes centrales TUMFTM. Il adapte les
1 350 portions géométriques ordonnées de V132 vers le format de profil de piste
attendu par le moteur de mouvement V161.

## Couverture
- Les 18 circuits officiels sont inclus, Hockenheim et Nürburgring compris.
- Chaque portion successive devient un point du profil de vitesse.
- La distance cumulée de chaque portion est conservée.
- Les avertissements de qualité propres aux circuits sont conservés.
- Les vitesses par catégorie sont reprises directement des quatre références
  V130 : lente 139,15 km/h, moyenne 220 km/h, rapide 279,8 km/h et ligne droite
  319,4 km/h.

## Statut des données
Les quatre vitesses V130 sont explicitement marquées
`provisional_distribution_only`. Elles servent déjà à répartir les temps
chronométriques par catégorie dans V132, mais ne sont pas des limites de vitesse
GPS mesurées. V223 les utilise comme enveloppe de simulation initiale avec la
provenance `MODELLED_FROM_EXISTING_ORDERED_GEOMETRY_AND_PROVISIONAL_CATEGORY_SPEEDS`.
Il n'invente aucune valeur et ne prétend pas produire une calibration empirique.

Hockenheim et Nürburgring sont générés à partir de leur géométrie complète même
s'ils n'ont pas d'ancre de qualification 2024 dans V130.

## Limites conservées
Ce profil ne modélise pas encore le grip réel, le banking, le dévers, les pneus,
la météo, le trafic, les trajectoires latérales ou les vitesses instantanées
observées. Les paramètres d'accélération, de freinage et de vitesse maximale
propres à chaque voiture restent des entrées distinctes de V161.

## Tests
`python -m unittest V223.test_f1_circuit_motion_profile_adapter_v223`
