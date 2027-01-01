# V454 — raccordement des largeurs de piste explicites

V454 ajoute le premier adaptateur de données réelles entre le référentiel
géométrique V393 et le contrat de piste V393 consommé par V451.

## Fonctionnement
- Lit les points source V393 au format distance, X, Y, largeur droite, largeur gauche.
- Construit directement `TrackGeometryV393`, sans reconstruire ni estimer les bords.
- Conserve le statut qualité et la provenance dans les métadonnées retournées.
- N'autorise que le statut `accepted_for_pilot`.
- Refuse les circuits non audités, les géométries rejetées et les candidats encore
  en attente de validation runtime.

## Portée actuelle
Deux circuits sont promus par la source : Monza et États-Unis. Canada et les
autres circuits non audités restent bloqués. Abu Dhabi est rejeté pour mismatch
géométrique. Hockenheim reste en attente de validation runtime. Le jeu ne doit
donc pas encore traiter les 18 pistes comme disposant de limites vérifiées.

Cette livraison ne raccorde pas encore le mouvement à V101 et ne prétend pas
activer l'arbitrage des deux roues en course live. Elle fournit toutefois une
entrée géométrique réelle et fail-closed, réutilisable par V451 dès que le
mouvement temporel et les dimensions des voitures seront fournis.

## Tests
`python -m unittest V454.test_track_geometry_source_adapter_v454`

## Validation d'intégration V454 → V451

Un test supplémentaire charge la géométrie Monza approuvée depuis V393 et la
transmet réellement à l'adaptateur V451 d'audit quatre roues. Le mouvement,
les dimensions et les cibles latérales de ce test sont des fixtures synthétiques
de test ; ils ne sont pas présentés comme une calibration de la monoplace live.

Cette validation prouve le raccordement logiciel géométrie → audit V451, pas
l'activation de l'arbitrage dans V261/V101.

## Blocage physique restant

V228 et V224 confirment que les 18 voitures n'ont pas de valeurs physiques
approuvées pour l'accélération, le freinage et la vitesse maximale. Les
caractéristiques statiques V120 ne sont pas converties en ces grandeurs.
Les dimensions voiture (longueur, largeur, empattement et voie) doivent aussi
être sourcées et validées avant l'audit réel. Aucune valeur de test n'est promue.
