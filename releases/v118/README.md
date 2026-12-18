# V118–V119 — Références empiriques et données de course

Cette livraison accompagne V117 sans modifier les règles validées.

## V118 — Qualification
- Référentiel des 18 circuits du jeu.
- 17 circuits disposent d'un meilleur temps de référence : 15 qualifications 2024 et deux résultats historiques (Hockenheim 2019, Nürburgring 2020).
- 16 circuits disposent d'un écart empirique entre les six meilleures équipes.
- Bahreïn reste sans temps individuel vérifié ; aucune valeur n'est interpolée.
- L'archive de qualification initiale contient un dossier `austin` qui est Miami, pas COTA. Il est exclu de la référence COTA.

## V119 — Course
- 15 courses 2024 auditées.
- Les dix exports requis (pilotes, tours, relais, arrêts, météo, race control, positions, résultats, intervalles, dépassements) sont non vides et valides sur les 15 événements.
- 830 relais pneus, cinq composés et 528 arrêts décrits.
- Médiane observée `lane_duration` : 23,6 s ; `stop_duration` : 2,95 s. Les champs restent séparés.
- Les exports course `car_data` et `location` échouent HTTP 422 pour les 15 événements.
- FP2 est disponible sur 11 week-ends classiques ; les quatre week-ends sprint 2024 n'en avaient pas.

## Validation et limites
22 tests ciblés V118–V119 réussis. Les références et statistiques sont descriptives : elles ne constituent pas des coefficients secondes/point, une loi d'usure, ni une nouvelle règle sportive. Les temps de course restent confondus par le carburant, le trafic, la météo, les neutralisations et l'état de piste.

## Paquet de travail associé
Le paquet complet de travail et le classeur de suivi V119 sont fournis comme fichiers de conversation. Le code source, les tests, les sorties détaillées JSON/CSV et les scripts de construction sont conservés dans le paquet V118–V119 local.
