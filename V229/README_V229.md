# V229 — réglages par circuit et vitesses réalistes

V229 répond au besoin de cohérence entre le tracé, les ailerons, les vitesses de pointe et les vitesses en virage.

## Réglages automatiques de départ
Les 18 circuits reçoivent une recommandation pour les 8 paramètres déjà validés :
- aileron avant et arrière : charge relative de 1 à 10 ;
- hauteur de caisse ;
- mode moteur course et qualification ;
- suspension ;
- répartition de freinage ;
- différentiel.

La recommandation tient compte de la proportion de lignes droites, virages lents, moyens et rapides issue de la géométrie V115. Exemple : Monza reçoit une faible charge d'aileron pour favoriser la vitesse de pointe ; Zandvoort reçoit une charge élevée pour privilégier l'appui dans les virages.

Il s'agit du réglage de départ automatique. Les trois séances d'essais libres et les retours du pilote/ingénieur restent nécessaires pour le peaufiner.

## Enveloppes de vitesse
Les 18 circuits disposent de plages cibles séparées pour :
- vitesse maximale en ligne droite, sans DRS ni aspiration : 292 à 355 km/h selon le profil ;
- virages lents : 105–150 km/h ;
- virages moyens : 155–215 km/h ;
- virages rapides : 210–280 km/h.

Les valeurs sont volontairement bornées à des ordres de grandeur crédibles pour une F1. Elles sont des objectifs de conception provisoires, pas des mesures GPS ni des performances déjà calibrées par voiture. Le moteur physique devra ensuite calculer la vitesse réellement atteinte en fonction de la puissance, de la traînée, de l'appui, de la masse, des pneus, du carburant et de la météo.

## Limites explicites
- Géométrie des 18 circuits issue de V115, qui est elle-même simplifiée.
- Pas de DRS, aspiration, vent ou dénivelé dans les plages de base.
- Les échelles d'ailerons sont relatives, pas des angles physiques.
- Aucun chiffre de performance n'est déduit des notes des pilotes.
- Aucune règle sportive, pondération ou caractéristique figée n'est modifiée.

## Test
`python -m unittest V229.test_f1_realistic_circuit_setup_speed_envelopes_v229 -v`
