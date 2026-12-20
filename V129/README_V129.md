# V129 — audit des preuves et sources de données

V129 ajoute un inventaire consultable des données réellement disponibles pour préparer une nouvelle saison.

## Résultat de l'audit

- Roster : 18 pilotes et 6 équipes validés.
- Géométrie : 18 profils simplifiés ; longueur et répartition de circuit uniquement.
- Potentiel statique moteur/châssis : 108 cellules approuvées (18 GP × 6 équipes).
- OpenF1 2024 : références descriptives sur 16 des 18 GP ; Hockenheim et Nürburgring restent sans référence 2024.
- Les archives 2024 contiennent des observations de chronos, relais, pneus, arrêts, météo et contrôle de course. Ces mesures décrivent la saison source et ne sont pas des valeurs du jeu.

## Données qui ne doivent pas être générées à partir des références historiques

Les chronos de base du jeu, les distances/nombres de tours, le carburant, les optima des huit réglages et la politique d'incidents/Safety Car restent manquants. Les médianes de temps aux stands et de météo sont affichées en statut « référence uniquement ». V129 n'en fait aucun défaut de production.

La stratégie slick est partiellement couverte : V94 valide une allocation fournie, mais ne calcule pas automatiquement les arrêts ni la dégradation du jeu.

## API et interface

- GET /api/new-game/source-audit retourne l'inventaire et les statuts par catégorie et par GP.
- L'écran Nouvelle partie affiche les catégories et leur provenance.
- L'audit ne lance aucune simulation et ne modifie aucune règle ou calibration.

## Tests

python -m pytest -q V129/test_f1_source_evidence_audit_v129.py
