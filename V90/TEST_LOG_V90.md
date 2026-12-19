# V90 — test log (2026-12-19)

- Tests : 5 passed, 0 failed.
- Vérification : sélection d'un snapshot de 18 voitures, validation du numéro de tour, rejet d'un snapshot incomplet, cycle deploy/queue/call-in/restart, rejet d'un tour absent.
- Périmètre : adaptateur V90 testé avec V87/V88 réels et un objet RaceResultV86 simulé pour isoler le contrat. Pas un test end-to-end du moteur physique V86.
