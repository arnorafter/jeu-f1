# V293 — recoupement indépendant des pertes aux stands 2025

V293 collecte les pages d'événement 2025 de Reference Lap pour les 16 circuits présents au calendrier de cette saison et correspondant au jeu.

## Méthode

Pour chaque arrêt vert comptabilisé, la page fournit :
- la perte mesurée par les chronos de tour : tour d'entrée + tour de sortie − deux tours normaux voisins ;
- la durée d'immobilisation propre à cet arrêt ;
- la durée totale de passage dans la voie des stands.

Le candidat comparable au champ V91 est calculé arrêt par arrêt comme `lane_loss - stationary`, puis résumé par la médiane des valeurs ajustées. Les arrêts sans durée d'immobilisation sont exclus de cette médiane. Les arrêts sous SC/VSC, drapeau rouge ou aberrants sont exclus par la source.

## Résultat épinglé

Le workflow [52346756146](https://github.com/arnorafter/jeu-f1/actions/runs/52346756146) a collecté 16/16 pages. Le dataset versionné `reference_lap_pit_loss_2025_v293.json` épingle les médianes ajustées, les tailles d'échantillon, les URLs, le snapshot de collecte et le hash de l'artefact.

Les candidats ajustés vont de 15,0 s (Belgique) à 25,4 s (Australie). Les échantillons vont de 6 à 37 arrêts verts ; Australie (6) et Zandvoort (8) restent à faible effectif.

## Limites

- Source tierce dérivée de Jolpica F1 et OpenF1, licence CC BY-NC-SA 4.0, usage non commercial.
- Une saison 2025 seulement ; les valeurs sont des candidats de calibration, pas des constantes homologuées.
- Hockenheim et Nürburgring ne figuraient pas au calendrier 2025 ; leurs données historiques sont dans V292 et restent gross-only.
- Aucun candidat V293 n'est automatiquement lié à `V91.pit_lane_loss_s`.
