# V129 — audit des preuves et de l'avancement des sources

V129 distingue les données déjà disponibles, les prototypes fonctionnels et les composants en développement. Une règle déjà validée dont le code est en cours ne doit pas être présentée comme une donnée manquante.

## Géométrie et chronos

- Géométrie détaillée disponible pour les 18 circuits.
- Référentiel de 1 350 portions successives : catégorie, longueur, rayon estimé et points début/fin.
- Quatre portions physiques exclusives : ligne droite, virage rapide, moyen et lent. Freinage et traction sont des expositions superposées.
- Réserves qualité : Abu Dhabi (+5,03 %), Zandvoort (+1,35 %), Imola (GeoJSON grossier de 84 points).
- V130 conserve 16 chronos de base ancrés au meilleur tour de qualification 2024 moins 1,000 seconde pour la voiture parfaite. V120 applique ensuite séparément les gains/pertes moteur-châssis.
- V132 intègre les 18 circuits et leurs 1 350 portions dans la matrice détaillée : 16 chronos ancrés et 2 lignes géométriques en attente d'ancre.
- Hockenheim et Nürburgring disposent de leurs géométries et de leurs cellules écurie/circuit, mais pas d'ancre 2024 ; aucun chrono historique n'est inventé.

## Autres composants

Les règles sont définies et les modules restent en développement : format autour de 70 tours, carburant avec marge d'un ou deux tours, huit réglages officiels et leurs optima, pneus/stratégie et temps de voie des stands. Météo, incidents et Safety Cars sont générés dynamiquement et aléatoirement ; aucun calendrier historique n'est rejoué.

## API et interface

- GET /api/new-game/source-audit expose les sources et les statuts.
- GET /api/new-game/base-chrono expose les chronos V130 ancrés ; GET /api/new-game/base-chrono-detailed expose les 18 lignes V132, avec les deux chronos non ancrés explicitement en attente.
- L'écran Nouvelle partie affiche les chronos de base et après correction voiture pour l'écurie choisie.
- L'audit ne lance aucune simulation.

## Tests

python -m pytest -q V129/test_f1_source_evidence_audit_v129.py
