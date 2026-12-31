# V361 — ajout des six géométries de circuits manquantes

## Sources et couverture
V361 ajoute six tracés sources aux 12 circuits déjà présents dans V141 :
- Silverstone — TUMFTM, tracks/Silverstone.csv ;
- Hockenheim — TUMFTM, tracks/Hockenheim.csv ;
- Nürburgring — TUMFTM, tracks/Nuerburgring.csv ;
- Spa-Francorchamps (GP de Belgique) — TUMFTM, tracks/Spa.csv ;
- Bahreïn (Sakhir) — TUMFTM, tracks/Sakhir.csv ;
- Imola — often-called-pk/all-f1-tracks-gps, circuits/it-1953.geojson.

Les cinq fichiers TUMFTM sont épinglés au commit e59595d1f3573b30d1ded6a08984935b957688e0. Ils contiennent x/y en mètres et les largeurs droite/gauche. Les données restent des lignes centrales lissées ; la source précise que la qualité varie selon le circuit.

Imola provient du commit fec8e4b0ea38e180342e675081fdc8e0d8f29ee6. Le LineString WGS84 fourni a été projeté en coordonnées locales métriques UTM zone 32N (EPSG:32632), origine au premier point. Aucune largeur n'est fournie par cette source : le champ reste explicitement null.

## Licences et attribution
- TUMFTM/racetrack-database : LGPL-3.0 ; les points d'origine sont attribués à © OpenStreetMap contributors. Voir LICENSE-TUMFTM-LGPL-3.0.txt et https://www.openstreetmap.org/copyright.
- often-called-pk/all-f1-tracks-gps : dépôt sous MIT ; conserver l'attribution et consulter LICENSE-IMOLA-MIT.txt. La provenance amont détaillée des coordonnées Imola n'est pas indépendamment auditée ici.

## Contrôle
python -m unittest discover -s V361 -v

L'audit contrôle six identités distinctes, provenance, coordonnées finies, compteurs et largeurs. Les longueurs calculées sont diagnostiques uniquement.

## Limites
V361 est additif ; V141 et V115 ne sont pas modifiés. Les six lignes ne certifient pas une précision topographique ou une télémétrie de course. Imola ne possède pas de largeur documentée dans la source utilisée. Aucun profil V115, chrono, coefficient, comportement Safety Car, dynamique véhicule ou règle sportive n'est modifié.
