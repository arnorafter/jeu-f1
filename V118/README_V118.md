# V118 — audit de préparation de nouvelle saison

V118 ajoute un audit déterministe et consultable de ce qui est réellement disponible pour créer une saison. Il contrôle le roster V53, les six écuries, le calendrier des 18 GP, les profils pilote V51 et les 18 profils géométriques V115/V116.

L'audit sépare trois états :
- **available** : source et données disponibles pour le périmètre annoncé ;
- **partial** : une partie est raccordée, mais la calibration complète ou la génération manque ;
- **missing** : aucune source approuvée n'est raccordée au générateur.

## Limites explicitement recensées

- Le potentiel moteur/châssis est documenté dans le référentiel figé, mais la matrice complète des poids normalisés par GP doit être disponible au runtime pour calculer automatiquement les chronos.
- Les chronos de base, la conversion du potentiel pilote en secondes, les distances/nombres de tours, le carburant et les optima des huit réglages ne sont pas générés.
- V94 valide une stratégie slick explicitement fournie ; il ne choisit pas les arrêts. La physique intermédiaire/pluie n'est pas intégrée.
- V117 accepte des plans de course explicites mais ne doit pas recevoir de valeurs synthétiques en production.

## API

GET /api/new-game/readiness renvoie les états, leurs sources, les manques et la politique fail_closed_no_unapproved_defaults. L'API ne démarre aucune simulation.

Aucune règle sportive, aucun coefficient, aucune valeur approuvée ni aucun historique ne sont modifiés.

Tests : python -m pytest -q V118/test_f1_new_game_readiness_v118.py


## Mise à jour V120

Le potentiel statique moteur/châssis n'est plus un élément partiel : V120 embarque les 18 profils de sollicitation normalisés et les 108 cellules officielles recalculées depuis le classeur figé. Les autres données manquantes (chronos de base, distance/tours, carburant, optima des réglages) continuent de verrouiller la génération complète de saison.
