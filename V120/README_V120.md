# V120 — générateur du potentiel statique moteur/châssis

V120 intègre la transcription exacte du classeur approuvé et figé le 19 décembre 2026. Le paquet versionné contient les notes moteur, les notes châssis, les 18 profils de sollicitations normalisées et les 108 cellules de référence moteur/châssis/voiture.

## Calcul
- Point neutre : 70.
- Moteur : 0,04 seconde par point et poids normalisé.
- Châssis : 0,02 seconde par point et poids normalisé.
- Potentiel statique voiture : somme moteur + châssis uniquement.
- Chaque résultat est recalculé et comparé à la cellule correspondante du classeur approuvé (tolérance 1e-10).
- La moyenne saisonnière par écurie doit rester nulle.

Le résultat positif signifie un temps gagné ; le résultat négatif signifie un temps perdu. Ce calcul ne constitue pas un chrono de base et n'intègre ni pilote, ni réglages, pneus, carburant, météo, trafic, stratégie ou fiabilité. Il ne modifie aucun coefficient.

## API
GET /api/new-game/car-potential?team=Ferrari renvoie les 18 gains/pertes statiques de l'écurie sur le calendrier officiel. Sans paramètre team, l'API renvoie les 108 cellules.

## Tests
python -m pytest -q V120/test_f1_car_potential_generator_v120.py


La transcription des données et la comparaison arithmétique initiale ont été contrôlées contre les 108 cellules de l'onglet « Détail moteur chassis » : erreur maximale observée inférieure à 2,3e-16 seconde par tour.
