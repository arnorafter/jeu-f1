# V117 — constructeur strict des plans de saison

V117 définit le contrat d'entrée entre une configuration de nouvelle partie et le moteur V103/V110. Il transforme les 18 pilotes officiels en 18 `RaceCarV91`, puis construit les 18 `GrandPrixPlanV103` à partir de paramètres de course explicitement fournis.

Chaque pilote doit fournir un chrono de base, un carburant initial, un composé de départ, une compétence d'équipe et une variation de rythme. Chaque GP doit fournir son nombre de tours, les températures sèches, la perte de temps aux stands, une graine, les arrêts slicks et, si nécessaire, un plan Safety Car cohérent avec son calendrier. **Périmètre actuel : course sèche uniquement** ; les stratégies intermédiaires/pluie et les changements météo restent à raccorder.

Le constructeur appelle la validation pneus V94 et contrôle les 18 pilotes, l'ordre des 18 GP, les arrêts et le calendrier Safety Car. Les plans produits peuvent être transmis directement à V110/V103. Le service web expose cette validation sans exécuter la course via `POST /api/new-game/validate-engine-inputs` ; la réponse confirme les 18 plans et indique explicitement que la simulation n'a pas démarré.

Les tests utilisent des paramètres synthétiques uniquement pour vérifier le câblage et les refus d'entrées incomplètes ; ces valeurs ne deviennent pas des valeurs par défaut du jeu.

V117 ne génère pas encore de chrono, de carburant, de nombre de tours ou de stratégie à partir d'hypothèses. L'interface devra alimenter ce contrat à partir de données de jeu approuvées ou de règles de génération validées.

Tests : `python -m pytest -q V117/test_f1_season_plan_builder_v117.py`.