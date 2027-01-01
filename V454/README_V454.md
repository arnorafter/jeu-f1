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
