# V298 — météo procédurale en direct dans le Grand Prix

V298 relie les observations V292 à la session interactive V261.

- À la préparation d'un GP, une timeline V292 unique est générée avec le GP, la distance et la graine déjà présents dans le plan de course.
- À chaque frontière de tour, V261 publie uniquement la ligne météo du tour courant : état, pluie, température de piste et d'air, humidité et vent.
- L'ingénieur de course répond désormais à la question MÉTÉO avec ces observations réellement générées.
- Un changement d'état météo observé peut produire un flash WEATHER_CHANGE, sans inventer d'incident ni de prévision.
- La timeline est reproductible ; aucune observation historique ou source externe n'est utilisée.

## Limite physique explicite

V298 est un raccordement d'observation et d'interface. Il ne transmet pas d'intensité de pluie au moteur V101. La session indique explicitement `physics_applied=false` et `wet_race_enabled=false`. V294 utilise actuellement un adaptateur V91 distinct et exige une intensité explicite ; V101 ne sait pas encore accepter ce contrat sans modifier son intégration. Aucun coefficient ni seuil de conversion humidité/intensité n'est inventé. Les pneus restent slicks et la physique pluie en direct demeure un chantier ultérieur.

## Tests

`python -m pytest -q V298/test_live_race_weather_v298.py V261/test_live_race_session_v261.py`
