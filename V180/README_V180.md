# V180 — collecte contrôlée des qualifications 2024 manquantes

V180 réutilise le kit OpenF1 fourni dans la bibliothèque, mais corrige deux limites importantes :
- les flux car_data/location sont téléchargés en CSV compressé en flux, sans charger des millions de lignes JSON en mémoire ;
- Austin est identifié par le circuit/la ville/la séance, jamais par le seul pays « United States » : Miami est explicitement rejeté.

## Cibles
Abu Dhabi, Mexico, Canada, Brazil, Australia, Imola, Barcelona, Austria, Zandvoort, Japan, Austin/COTA et China.

Les trois GP Bahreïn, Silverstone et Spa restent couverts par le classeur télémétrique séparé. Hockenheim 2019 et Nürburgring 2020 ne sont pas inclus dans les qualifications 2024.

## Sortie
- Téléchargement brut dans un répertoire temporaire.
- Inventaire compact versionné : session_key, meeting_name, circuit_short_name, nombre de tours, échantillons car_data/location et tailles de fichiers.
- Les gros flux bruts ne sont pas commités dans GitHub.
- Le workflow conserve une archive temporaire pour audit.

## Gouvernance
Les pilotes 2024 restent des répétitions de mesure du circuit, jamais les 18 pilotes du jeu. V180 ne calcule aucun score pilote, aucune seconde et aucun coefficient.

## Tests
`PYTHONPATH=. python -m pytest -q V180/test_f1_v180_session_matching.py`
