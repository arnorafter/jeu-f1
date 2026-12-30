# V307 — provenance des sept expositions télémétriques manquantes

V307 recoupe les sept circuits absents de V174 avec le registre d'exclusion V178, sans chercher à requalifier la géométrie en télémétrie.

## Diagnostic exact
- **Données car_data de qualifications absentes** : Mexique, Chine, Zandvoort, Australie.
- **Mauvaise session** : Brésil. Les flux disponibles concernent le sprint, pas les qualifications.
- **Aucun flux continu GPS/car_data de qualifications** : Hockenheim, Nürburgring.

V178 valide séparément 7 autres circuits sur 42 tours (Bahreïn, Silverstone, Spa, Canada, Japon, Monza, Autriche). Ces sept circuits sont déjà dans le périmètre des 11 circuits V174 ; V178 ne comble donc aucun des sept trous du calendrier de jeu.

Abu Dhabi et Imola sont exclus de la validation V178 pour défaut d'alignement géométrique ; Espagne/Barcelone dépasse la porte de 10 m ; le dossier étiqueté Austin identifie en réalité Miami. Ces exclusions V178 ne signifient pas que ces quatre circuits manquent dans le diagnostic V174.

## Gouvernance
La source V178 est lue directement par le code et son SHA est épinglé dans l'artefact V307. Les statuts et raisons sont comparés à la source réelle : l'audit échoue si une raison est modifiée. Aucune exposition n'est imputée, aucun chrono n'est calculé, aucun pilote du jeu n'est rapproché des pilotes de mesure, aucun coefficient n'est changé.

Test : `PYTHONPATH=V307:V305:V304:V178 python -m pytest -q V307/test_missing_telemetry_provenance_audit_v307.py`.
