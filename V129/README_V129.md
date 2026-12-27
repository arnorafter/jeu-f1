# V129 — audit des preuves et de l'avancement des sources

V129 distingue les données déjà disponibles, les prototypes fonctionnels et les composants en développement. Une règle déjà validée dont le code est en cours ne doit pas être présentée comme une donnée manquante.

## Géométrie et chronos

- Géométrie détaillée disponible pour les 18 circuits.
- Référentiel de 1 350 portions successives : catégorie, longueur, rayon estimé et points début/fin.
- Quatre portions physiques exclusives : ligne droite, virage rapide, moyen et lent. Freinage et traction sont des expositions superposées.
- Réserves qualité : Abu Dhabi (+5,03 %), Zandvoort (+1,35 %), Imola (GeoJSON grossier de 84 points).
- V130 conserve 18 chronos de base : 16 références 2024, Hockenheim Q2 2019 et Nürburgring Q2 2020, chacun moins 1,000 seconde pour la voiture parfaite. V120 applique ensuite séparément les gains/pertes moteur-châssis.
- V132 intègre les 18 circuits et leurs 1 350 portions dans la matrice détaillée : 18 chronos ancrés et 108 cellules écurie/circuit calculables.
- Hockenheim et Nürburgring utilisent leurs meilleures références Q2 officielles disponibles (2019 et 2020) ; aucune phase non autorisée n'est utilisée.

## Autres composants

Les règles sont définies et les modules restent en développement : format autour de 70 tours, carburant avec marge d'un ou deux tours, huit réglages officiels et leurs optima, pneus/stratégie et temps de voie des stands. Météo, incidents et Safety Cars sont générés dynamiquement et aléatoirement ; aucun calendrier historique n'est rejoué.

## API et interface

- GET /api/new-game/source-audit expose les sources et les statuts.
- GET /api/new-game/base-chrono expose les chronos V130 ancrés ; GET /api/new-game/base-chrono-detailed expose les 18 lignes V132, avec 18 chronos calculés et la provenance des deux ancres allemandes.
- L'écran Nouvelle partie affiche les chronos de base et après correction voiture pour l'écurie choisie.
- L'audit ne lance aucune simulation.

## Tests

python -m pytest -q V129/test_f1_source_evidence_audit_v129.py
