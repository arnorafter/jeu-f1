# V180 — collecte contrôlée des qualifications 2024 manquantes

V180 réutilise le kit OpenF1 fourni, en corrigeant trois limites importantes :

1. Les flux car_data/location sont téléchargés en CSV compressé en flux, avec le paramètre OpenF1 `csv=true`.
2. Les endpoints haute fréquence ne sont jamais interrogés sur toute une séance : l'API renvoie HTTP 422 pour les requêtes globales trop volumineuses. V180 récupère les six références sèches exactes validées par V140 (pilote + numéro de tour + durée), puis télécharge les deux flux par pilote et par fenêtre temporelle du tour. Aucun remplacement par un autre tour n'est autorisé.
3. Austin est identifié par le circuit/la ville/la séance, jamais par le seul pays « United States » : Miami est explicitement rejeté.

## Cibles
Abu Dhabi, Mexico, Canada, Brazil, Australia, Imola, Barcelona, Austria, Zandvoort, Japan, Austin/COTA et China.

Les trois GP Bahreïn, Silverstone et Spa restent couverts par le classeur télémétrique séparé. Hockenheim 2019 et Nürburgring 2020 ne sont pas inclus dans les qualifications 2024.

## Résultat de collecte — workflow 51137541833 (ancienne sélection, non exploitable pour la calibration sèche)
- 13 cibles sur 12 avec inventaire exploitable ; aucune cible manquante.
- 72 tours retenus : six tours, un par pilote, pour chacun des 13 circuits.
- 21 701 échantillons `car_data` et 22 087 positions GPS.
- Chaque tour retenu possède des échantillons dans les deux flux.
- L'artefact brut `v180-openf1-qualifying-raw` a été téléversé pour audit ; il n'est pas commité dans Git.
- Le workflow et les tests de correspondance des séances ont terminé avec succès.

Cette ancienne collecte a récupéré les flux mais sa règle de sélection ne correspondait pas partout aux six tours secs de V140 (écarts détectés notamment au Brésil et au Canada). Elle est conservée comme trace d'audit, mais ne doit pas servir à la calibration. La nouvelle version impose les références V140 exactes et relance la collecte.

## Sortie
- Téléchargement brut dans un répertoire temporaire, organisé par circuit, pilote de référence et tour.
- Inventaire compact versionné : session_key, meeting_name, circuit_short_name, six tours retenus, fenêtres temporelles, nombres d'échantillons car_data/location et tailles de fichiers.
- Les gros flux bruts ne sont pas commités dans GitHub ; ils sont conservés comme artefact temporaire pour audit.

## Gouvernance
Les pilotes 2024 restent des échantillons de mesure du circuit, jamais les 18 pilotes du jeu. V180 ne calcule aucun score pilote, aucune seconde et aucun coefficient.

## Tests
`PYTHONPATH=. python -m pytest -q V180/test_f1_v180_session_matching.py`


## Correction V180.1 — sélection sèche contrôlée

La collecte a révélé que « meilleur tour par pilote » ne garantit pas les six tours secs retenus par V140 : au Canada et au Brésil, les pilotes/tours retenus divergeaient. V180.1 importe donc l'inventaire V140 et télécharge uniquement les six couples pilote/tour exacts. La durée OpenF1 doit correspondre à la durée V140 à 0,001 s près ; sinon le job échoue sans substituer un tour potentiellement humide.


## Extension V180.2 — Monza

Monza est ajouté aux 13 cibles : V140 possède déjà six tours secs de référence pour ce circuit, et la géométrie détaillée est présente dans le classeur source. Les six couples pilote/tour sont sélectionnés exactement depuis V140, comme pour les douze autres circuits ; la validation d'alignement V182 reste obligatoire avant toute exploitation.
