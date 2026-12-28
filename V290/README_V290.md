# V290 — source météo OpenF1 explicitement sélectionnée

V290 ajoute un adaptateur de données météo de course, sans valeur par défaut ni sélection automatique d'une ancienne course.

- L'appel exige un `session_key` OpenF1 numérique fourni explicitement pour le GP et vérifie via l'endpoint `sessions` qu'il correspond à une unique session Race.
- Les températures d'air et de piste sont calculées comme médianes des observations finies de la session Race sélectionnée.
- Une réponse vide ou incomplète bloque : aucune température n'est fabriquée.
- V290 ne choisit pas les sessions, ne remplace jamais une paire de températures déjà saisie et refuse les paires partielles.
- Les résultats gardent la provenance OpenF1, la clé de session, le nombre d'observations et l'intervalle temporel.
- La météo historique V123 reste descriptive et ne devient pas automatiquement une entrée de simulation.
- Les GP sans session OpenF1 sélectionnée, notamment les deux circuits allemands dans les données publiques 2024, restent bloquants.

L'API OpenF1 expose les températures d'air et de piste par minute via `GET /v1/weather`. L'adaptateur utilise uniquement cette ressource documentée. Il ne résout pas les 18 champs de perte pit lane.

Test ciblé : `python -m pytest -q V290/test_openf1_race_weather_source_v290.py`
