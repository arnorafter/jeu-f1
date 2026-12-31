# V299 — pont physique V101 ↔ V294

V299 démontre le raccordement du moteur live/event-driven V101 à la configuration pluie gardée V294.

## Ce qui est livré
- V101 accepte la sous-classe `RainEnabledRaceConfigV294` : sa validation spécialisée V294 conserve le garde-fou V91 tout en autorisant uniquement la table `rain_by_lap` contrôlée.
- La boucle V101 lit déjà cette table à chaque tour et transmet l'intensité à `LapConditions` V40 pour les 18 voitures.
- V299 compose explicitement la configuration et conserve les callbacks V101 : Safety Car/événements et commandes joueur par tour.
- Un chemin convertit une timeline V292 en tours pluvieux via V294, mais exige une intensité explicite fournie par l'appelant.

## Limites
- Aucun mapping automatique de `track_wetness` V292 vers `rain_intensity` V40 n'est ajouté.
- Aucun composé intermédiaire/pluie n'est créé : V40 et les arrêts restent Soft/Medium/Hard.
- V299 ne change aucun coefficient V40/V41, règle sportive, barème ou chronométrage.
- L'adaptateur n'est pas activé dans V261 par défaut. L'activation de pluie en partie attend une intensité/scénario de production approuvé ; les sessions live courantes restent fail-closed.

## Tests
`python -m pytest -q V299/test_live_rain_bridge_v299.py`
