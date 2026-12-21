# V145 — Australie : freinage et traction à partir de car_data

- Source : archive originale `TELEMETRIE_F1_RESULTATS.zip`, séance de qualification Australie 2024.
- Six tours secs strictement identiques aux références GPS V144 : pilotes 1, 55, 11, 16, 4 et 81.
- 284 à 295 mesures car_data originales par tour ; aucun rééchantillonnage ni interpolation des canaux.
- Canaux conservés : date relative, vitesse, frein (0–100), accélérateur (0–100), rapport engagé.
- Intégration trapézoïdale entre mesures ; rattachement temporel aux portions V132 via les projections GPS V144/V138.
- Exposition freinage : temps où brake > 0 et intégrale de pression normalisée.
- Exposition accélérateur : temps à throttle >= 95.
- Proxy traction exploratoire conservé séparément : throttle >= 95 et vitesse < 200 km/h.
- Couverture réelle, trous temporels et nombre de transitions freinage documentés par tour.

Freinage et traction restent des expositions superposées aux quatre portions physiques. Elles ne s'ajoutent pas au chrono du tour et ne modifient aucune vitesse V132, aucun coefficient de production, réglage, règle sportive ou simulation.
