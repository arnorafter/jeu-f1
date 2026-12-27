# V180 — collecte contrôlée des qualifications 2024 manquantes

V180 réutilise le kit OpenF1 fourni, en corrigeant trois limites importantes :

1. Les flux car_data/location sont téléchargés en CSV compressé en flux, avec le paramètre OpenF1 `csv=true`.
2. Les endpoints haute fréquence ne sont jamais interrogés sur toute une séance : l'API renvoie HTTP 422 pour les requêtes globales trop volumineuses. V180 sélectionne d'abord les six meilleurs tours valides (un meilleur tour par pilote), puis télécharge les deux flux par pilote et par fenêtre temporelle du tour.
3. Austin est identifié par le circuit/la ville/la séance, jamais par le seul pays « United States » : Miami est explicitement rejeté.

## Cibles
Abu Dhabi, Mexico, Canada, Brazil, Australia, Imola, Barcelona, Austria, Zandvoort, Japan, Austin/COTA et China.

Les trois GP Bahreïn, Silverstone et Spa restent couverts par le classeur télémétrique séparé. Hockenheim 2019 et Nürburgring 2020 ne sont pas inclus dans les qualifications 2024.

## Résultat de collecte — workflow 51137541833
- 12 cibles sur 12 avec inventaire exploitable ; aucune cible manquante.
- 72 tours retenus : six tours, un par pilote, pour chacun des 12 circuits.
- 21 701 échantillons `car_data` et 22 087 positions GPS.
- Chaque tour retenu possède des échantillons dans les deux flux.
- L'artefact brut `v180-openf1-qualifying-raw` a été téléversé pour audit ; il n'est pas commité dans Git.
- Le workflow et les tests de correspondance des séances ont terminé avec succès.

Cette réussite valide la récupération des flux, pas encore l'alignement géométrique GPS/centreline ni les volumes des six familles. Ces contrôles restent obligatoires avant toute exploitation chronométrique.

## Sortie
- Téléchargement brut dans un répertoire temporaire, organisé par circuit, pilote de référence et tour.
- Inventaire compact versionné : session_key, meeting_name, circuit_short_name, six tours retenus, fenêtres temporelles, nombres d'échantillons car_data/location et tailles de fichiers.
- Les gros flux bruts ne sont pas commités dans GitHub ; ils sont conservés comme artefact temporaire pour audit.

## Gouvernance
Les pilotes 2024 restent des échantillons de mesure du circuit, jamais les 18 pilotes du jeu. V180 ne calcule aucun score pilote, aucune seconde et aucun coefficient.

## Tests
`PYTHONPATH=. python -m pytest -q V180/test_f1_v180_session_matching.py`


## Correction V180.1 — références exactes V140 et ajout de Monza

L'audit de provenance a révélé que la sélection initiale des six tours n'était pas fidèle aux références sèches V140 sur certains circuits (notamment Brésil et Canada). V180.1 ne choisit plus simplement les tours les plus rapides observés dans la séance : il exige les six couples pilote/tour exacts de V140, vérifie chaque durée à 0,001 s et échoue sans substitution si une référence manque. Austin reste identifié par COTA/ville et Miami est explicitement exclu.

- Run de collecte : 52168314566 ; artefact brut : 18000110355.
- 13 circuits, dont Monza ; 78 tours exacts (6 par circuit), tous avec car_data et location.
- 23 581 échantillons car_data et 24 104 positions GPS.
- Tests V180.1 : 8 réussis, 12 sous-tests réussis.
- Inventaire versionné : telemetry_inventory_v180_20261227_run52168314566.json.

Les anciens résultats V180 restent conservés comme historique. La matrice V183.1 s'appuie sur V180.1/V181.1/V182.1 ; elle ne revendique toujours pas une calibration physique terminée.
