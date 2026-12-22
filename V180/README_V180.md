# V180 — collecte contrôlée des qualifications 2024 manquantes

V180 réutilise le kit OpenF1 fourni, en corrigeant trois limites importantes :

1. Les flux car_data/location sont téléchargés en CSV compressé en flux, avec le paramètre OpenF1 `csv=true`.
2. Les endpoints haute fréquence ne sont jamais interrogés sur toute une séance : l'API renvoie HTTP 422 pour les requêtes globales trop volumineuses. V180 sélectionne d'abord les six meilleurs tours valides (un meilleur tour par pilote), puis télécharge les deux flux par pilote et par fenêtre temporelle du tour.
3. Austin est identifié par le circuit/la ville/la séance, jamais par le seul pays « United States » : Miami est explicitement rejeté.

## Cibles
Abu Dhabi, Mexico, Canada, Brazil, Australia, Imola, Barcelona, Austria, Zandvoort, Japan, Austin/COTA et China.

Les trois GP Bahreïn, Silverstone et Spa restent couverts par le classeur télémétrique séparé. Hockenheim 2019 et Nürburgring 2020 ne sont pas inclus dans les qualifications 2024.

## Sortie
- Téléchargement brut dans un répertoire temporaire, organisé par circuit, pilote de référence et tour.
- Inventaire compact versionné : session_key, meeting_name, circuit_short_name, six tours retenus, fenêtres temporelles, nombres d'échantillons car_data/location et tailles de fichiers.
- Les gros flux bruts ne sont pas commités dans GitHub ; ils sont conservés comme artefact temporaire pour audit.

## Gouvernance
Les pilotes 2024 restent des échantillons de mesure du circuit, jamais les 18 pilotes du jeu. V180 ne calcule aucun score pilote, aucune seconde et aucun coefficient.

## Tests
`PYTHONPATH=. python -m pytest -q V180/test_f1_v180_session_matching.py`
