# V292 — résolution automatique meeting → session Race

V292 supprime le besoin de saisir manuellement une clé de session lorsque le GP et son année de référence sont connus :
1. interroge `/v1/meetings?year=...` ;
2. sélectionne exactement un meeting non annulé par alias de `circuit_short_name` ;
3. interroge `/v1/sessions?meeting_key=...` ;
4. sélectionne exactement une session `Race`.

Toute ambiguïté, absence ou année antérieure à 2023 est bloquante. Les deux circuits allemands (Hockenheim 2019 et Nürburgring 2020) restent volontairement rejetés : ils précèdent la couverture historique OpenF1. Les alias ne sont pas des clés codées en dur ; les clés sont lues dans la réponse API à l'exécution.

Référence API : documentation officielle OpenF1, sections Meetings, Sessions et Weather. Tests hors réseau : `python -m pytest -q V292/test_openf1_race_session_resolver_v292.py`.
