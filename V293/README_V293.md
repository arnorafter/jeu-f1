# V293 — raccord météo procédurale aux plans de saison

V293 relie le générateur V292 au contrat réel du constructeur de plans V117 sans réécrire V117, V119, V91 ni les archives.

## Fonctionnement
- build_season_plans_v293(payload) accepte le schéma V117 de saison.
- Les graines de course explicitement fournies sont conservées. Les graines manquantes sont générées avec V273 à partir de season_name, comme dans le contrat V117.
- Si une température d'air ou de piste manque, V292 génère une timeline sèche déterministe et V293 remplit uniquement le ou les champs manquants à partir du premier tour.
- Si les deux températures sont explicitement fournies, elles sont conservées exactement.
- Les 18 plans finaux sont construits et validés par le vrai constructeur V117.
- launch_season_v293(payload, destination, ...) transmet ensuite le payload complété au véritable lanceur V119 : IA rivale, carburant, stratégie pneus, simulation des 18 GP et export restent exécutés par V119. Le rapport météo V293 est ajouté au tableau de saison créé.
- Le rapport conserve la timeline sèche complète pour chaque GP généré, la provenance, la graine et les champs remplis.

## Limite physique explicite
V91 rejette encore toute intensité de pluie non nulle : son intégration pneumatique intermédiaire/pluie n'est pas implémentée. V293 reste donc strictement en météo sèche et transmet à V91 son contrat météo statique existant. Il ne prétend pas appliquer de météo tour par tour aux chronos, à l'usure ou aux décisions de pneus. Les fenêtres validées V255 (sec 0–20, intermédiaire 30–60, pluie 70–100) ne sont pas modifiées.

Le raccordement dynamique de la pluie nécessitera une version ultérieure du moteur physique, des tests de non-régression et une validation spécifique avant activation. Aucune valeur historique n'est requise, aucune règle sportive n'est modifiée et aucun service payant n'est utilisé.

## Tests
python -m pytest -q V293/test_season_weather_binding_v293.py
