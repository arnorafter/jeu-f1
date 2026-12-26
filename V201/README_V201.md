# V201 — offsets latéraux GPS signés

## Objectif
Mesurer le décalage latéral signé de chaque trajectoire GPS par rapport aux centerlines V141 disponibles, puis isoler les mesures strictement encadrant ou les plus proches de l'horodatage source de chaque événement.

## Méthode
- Réutiliser l'alignement rigide ICP et la projection longitudinale V194.
- Projeter chaque point GPS transformé sur un segment de centerline et calculer la distance perpendiculaire signée par produit vectoriel.
- Définir le signe positif comme la gauche du sens de déplacement estimé ; inverser la convention lorsque le sens de progression est REVERSE.
- Comparer les pilotes uniquement aux timestamps GPS exactement communs.
- Conserver les lignes de tour complet pour audit, mais distinguer explicitement le point GPS commun le plus proche de l'événement et les deux mesures enregistrées qui l'encadrent (avant/à et après/à).
- Aucun point n'est interpolé entre ces timestamps.

## Limites
- Les centerlines V141 sont disponibles pour 12 circuits seulement ; les autres restent explicitement sans géométrie.
- Un offset de part et d'autre de la centerline n'est pas une preuve de voitures côte à côte : la largeur de piste, la largeur des voitures, la position réelle des roues et l'incertitude GPS ne sont pas modélisées.
- Les trajectoires de chaque pilote sont alignées indépendamment sur le même tracé ; les erreurs d'alignement restent visibles dans les résultats.
- Les décomptes sur le tour complet ne doivent pas être interprétés comme une présence simultanée côte à côte au moment de l'événement.
- Aucun seuil spatial ou temporel n'est introduit.
- Tous les événements restent `pass_confirmed=false`. Aucune règle sportive, pondération, calibration ou donnée du jeu n'est modifiée.

## Tests
`PYTHONPATH=. pytest -q V201/test_audit_gps_lateral_offsets_v201.py`

## Exécution
`python -m V201.audit_gps_lateral_offsets_v201 --v192 V192/full_lap_overtake_telemetry_v192.json`
