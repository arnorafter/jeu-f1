# V358 — contrat explicite des sources géométrie → mouvement

## Objectif
V358 fournit un résolveur explicite de profils de piste compatibles avec V161.
Il ne remplace ni V115, V141, V132, V223, V162, V160 ou V227 : il rend leurs
périmètres et provenances explicites à la frontière entre géométrie et mouvement.

## Sources séparées
- **V115 — 18 profils simplifiés** : longueur de tour et parts de portions.
  Ce niveau ne contient pas de points locaux de vitesse et ne peut pas être
  utilisé directement comme profil de vitesse V161.
- **V141 — 12 centerlines externes TUMFTM** : coordonnées géométriques source.
  Elles ne sont ni télémétrie de voiture ni certification topographique.
  V162 peut en dériver un profil modélisé uniquement si l'appelant fournit
  explicitement une accélération latérale maximale et une vitesse maximale.
- **V132 — 18 circuits / 1 350 portions ordonnées** : géométrie de portions
  conservée dans le dépôt.
- **V223 — 18 profils compatibles V161** : V132 associé aux quatre références
  de vitesse par catégorie de V130, qui restent provisoires.
- **V160/V161** : moteur longitudinal et intégration des états de mouvement.
  Les entrées physiques par voiture restent distinctes et ne sont pas déduites
  des notes pilote, des chronos ou des caractéristiques moteur/châssis V120.

## Contrat V358
L'appelant choisit obligatoirement une source :
- `ordered_portions_v223` : disponible pour les 18 circuits, statut
  `PROVISIONAL_EXPLORATORY_ONLY`.
- `centerline_v141_modelled` : disponible uniquement pour les 12 centerlines
  V141, avec hypothèses V162 explicitement fournies.

Aucun repli automatique n'est permis. Une demande V141 pour Hockenheim ou
Nürburgring échoue clairement au lieu de basculer vers V223. Les hypothèses
V162 ne peuvent pas être passées au chemin V223. V115 est inventorié, mais
refusé comme profil de vitesse local.

## Périmètre du calendrier
Le dépôt V114/V130/V132/V223 définit actuellement 18 Grands Prix au total.
Hockenheim et Nürburgring figurent dans ces 18 entrées avec leurs ancres
historiques distinctes ; ils ne sont pas des références de qualification 2024.
V358 ne modifie pas le calendrier.

## Tests
`python -m unittest V358.test_f1_geometry_motion_source_resolver_v358 -v`

Les tests valident le contrat et le raccord logiciel. Les hypothèses V162 et
les entrées synthétiques de tests ne constituent pas une calibration F1.
Aucune règle sportive, aucun coefficient, aucun chrono de référence ni aucune
version historique n'est modifié.
