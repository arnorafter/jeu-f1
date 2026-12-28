# V117 — constructeur strict des plans de saison

V117 définit le contrat d'entrée entre une configuration de nouvelle partie et le moteur V103/V110. Il transforme les 18 pilotes officiels en 18 `RaceCarV91`, puis construit les 18 `GrandPrixPlanV103` à partir de paramètres de course explicitement fournis.

Chaque pilote doit fournir un chrono de base, un carburant initial, un composé de départ, une compétence d'équipe et une variation de rythme. Chaque GP doit fournir son nombre de tours, les températures sèches, la perte de temps aux stands, une graine, les arrêts slicks et, si nécessaire, un plan Safety Car cohérent avec son calendrier. **Périmètre actuel : course sèche uniquement** ; les stratégies intermédiaires/pluie et les changements météo restent à raccorder.

Le constructeur appelle la validation pneus V94 et contrôle les 18 pilotes, l'ordre des 18 GP, les arrêts et le calendrier Safety Car. Les plans produits peuvent être transmis directement à V110/V103. Le service web expose cette validation sans exécuter la course via `POST /api/new-game/validate-engine-inputs` ; la réponse confirme les 18 plans et indique explicitement que la simulation n'a pas démarré.

Les tests utilisent des paramètres synthétiques uniquement pour vérifier le câblage et les refus d'entrées incomplètes ; ces valeurs ne deviennent pas des valeurs par défaut du jeu.

V117 ne génère pas encore de chrono, de carburant, de nombre de tours ou de stratégie à partir d'hypothèses. L'interface devra alimenter ce contrat à partir de données de jeu approuvées ou de règles de génération validées.

Tests : `python -m pytest -q V117/test_f1_season_plan_builder_v117.py`.

## Historical race telemetry integration — V123

The committed OpenF1 2024 archive is transformed into per-GP empirical references.
Only sessions explicitly named `Race` are used; sprint sessions are excluded.
The reference package contains robust lap-time summaries, observed race-lap
counts, driver counts, tyre-stint compounds and lengths, pit-duration fields
when present, weather medians and Safety Car message counts.

V117 attaches the matching reference to each Grand Prix plan. V103 carries it
through the race result without applying it to the physical model. V104 publishes
it beside each round, and V111 exposes it at
`GET /api/new-game/race-reference`. The new-game screen displays the available
historical references.

This is deliberately a historical briefing layer, not a rules or coefficient
change. It does not overwrite race distance, base lap times, fuel, tyre wear,
pit-lane loss, Safety Car probability, weather inputs, driver/car ratings or
setup optima. The 2024 archive covers 16 of the 18 game circuits; Hockenheim
and Nürburgring retain their approved simplified geometry profiles without
fabricated telemetry.

Run:
```bash
python -m unittest discover -s V122 -p "test_*.py" -v
python -m unittest discover -s V123 -p "test_*.py" -v
python V123/f1_historical_race_reference_v123.py
```



## Intégration des graines techniques V273

V117 est maintenant raccordé directement au générateur déterministe V273. Si une manche ne fournit pas de graine et que le payload contient `season_name`, le constructeur complète uniquement les graines manquantes pour les 18 GP. Les graines explicitement fournies dans `rounds[].seed` sont conservées exactement ; les autres sont dérivées du nom de saison et du nom officiel du GP.

Si une graine manque sans `season_name`, V117 refuse le payload et demande soit un nom de saison pour V273, soit 18 graines explicites. Les graines ne déterminent aucun choix sportif et cette intégration ne remplit aucun autre champ obligatoire. Le calendrier officiel et l'ordre des 18 GP restent contrôlés.

Tests ajoutés : génération reproductible des 18 graines, préservation d'une graine explicitement fournie et refus d'une graine manquante sans nom de saison.


## Addendum V275 — chronos propres à chaque circuit

V117 associe à chaque plan de course le chrono neutre V132 du GP correspondant. Le champ pilote `base_lap_time_s` n'est plus requis. Le gain voiture V120 demeure une couche distincte appliquée une seule fois par V92.
