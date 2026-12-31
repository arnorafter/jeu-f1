# V309 — récupération des expositions télémétriques de cinq circuits

## Pourquoi V309 après V307 ?
Le V307 historique décrivait correctement les limites de l'archive `DONNEES_F1_COMPLETES_RESULTATS.zip` utilisée alors : elle ne contenait pas les flux car_data/location requis pour quatre circuits et son dossier Brésil ne pointait pas vers la qualification. Une seconde archive dédiée, `TELEMETRIE_F1_RESULTATS.zip`, fournit toutefois des sessions OpenF1 de qualification 2024 distinctes pour ces cinq circuits. V309 exploite cette source séparée ; il ne réécrit pas le constat historique V307 sur la première archive.

## Sources et empreintes
- `TELEMETRIE_F1_RESULTATS.zip` : télémétrie OpenF1 de qualification 2024 pour Mexico, Brazil, Australia, Zandvoort et China. SHA-256 : `75838d7300ce70f2d9df8c7f91f81635db43925b489dc131535e4e2acfff94de`.
- `DONNEES_F1_COMPLETES_RESULTATS.zip` : météo horodatée des mêmes séances. SHA-256 : `cf65f98ae2b3612ab066eace5baac57573531b94406449a5737bcf3a2f9a5d10`.

Les clés de session des fichiers `car_data`, `location`, `laps` et `weather` sont contrôlées et doivent toutes correspondre.

## Méthode
V309 réutilise directement `process_circuit` de V174, sans modifier ses définitions d'événements : deux tours secs les plus rapides avec secteurs complets et sans tour de sortie par pilote ; alignement GPS/car data à 350 ms ; filtre météo au milieu du tour ; distance valide minimale de 65 % ; moyenne par pilote puis médiane entre pilotes. Le contrôle qualité V181 est appliqué à chaque tour sélectionné : au moins 200 échantillons par flux et au moins 94 % de la durée couverte par des intervalles de 0,75 s ou moins, sans interpolation.

## Résultat
- Mexico : 40 tours / 20 pilotes instrumentés.
- Brazil : 34 tours secs / 19 pilotes ; 197 tours candidats humides exclus, sans mélange dans la base sèche.
- Australia : 38 tours / 19 pilotes.
- Zandvoort : 38 tours / 19 pilotes.
- China : 40 tours / 20 pilotes.

Les couvertures médianes de distance valide sont comprises entre 81,52 % et 86,53 %. Ces extractions restent des diagnostics télémétriques, pas des secondes par point ni une calibration finale.

## Limites
V309 ne traite que les cinq circuits ajoutés par cette archive dédiée. Hockenheim et Nürburgring sont traités séparément dans V308. V309 ne modifie aucun coefficient V2, aucune note du roster, aucune règle sportive et aucun code de course. Les pilotes de télémétrie sont uniquement des instruments de mesure ; aucun rapprochement avec les 18 pilotes du jeu n'est effectué.

## Exécution
```bash
python -m pytest -q V309/test_missing_circuit_exposures_v309.py
```
