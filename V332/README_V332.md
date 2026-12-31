# V332 — simulation complète intégrée sur 18 GP

V332 lance une saison complète de référence **tous pilotes et toutes écuries en IA**. Aucun choix d'écurie joueur n'avait été enregistré ; ce mode permet donc de tester les 18 courses sans en choisir une à sa place.

## Intégrations exécutées

- V272 distances officielles ; V275 chronos neutres ; V273 graines déterministes ; V320 pertes voie des stands.
- V254 décisions IA sur les trois séances d'essais et huit réglages ; V322 fiches ingénieur ; V253 pénalités de réglages en course.
- V282 calcul du carburant Performance selon la note tactique et deux tours de réserve.
- V287 stratégie slick sèche de tous les pilotes, validée par V284/V94.
- V120/V92 potentiel moteur-châssis ; V318/V316/V319 chronométrie et affinité pilote/circuit dans V103.
- V292 météo sèche déterministe, V294/V295 orchestration météo, V95 points et V96 championnats.

Les 18 courses sont exécutées avec le moteur de course complet V101/V102, et les résultats sont projetés dans le format dashboard V104/V296.

## Périmètre honnête

Ce lancement est une simulation intégrée de référence, pas encore une carrière joueur. Les choix des trois pilotes de l'écurie humaine ne sont pas inventés. Le modèle d'incidents/Safety Car dynamique n'est pas activé faute de politique de production ; aucun Safety Car n'est programmé dans cette simulation. La météo est volontairement forcée au sec pour cette baseline. Les composés intermédiaires/pluie ne sont pas utilisés : V294 conserve les slicks et la physique pluie existante, sans prétendre intégrer les composés pluie. Le développement/budget n'est pas simulé.

La politique V287 est une heuristique IA déclarée provisoire, pas une calibration d'usure. Les réglages V254 sont des choix imparfaits fondés sur l'information publique, validés par les fiches V322 ; aucun optimum caché n'est communiqué à l'IA.

## Exécution

```bash
python -m V332.full_season_ai_simulation_v332 --output V332/season_simulation_v332.json
python -m unittest V332.test_full_season_ai_simulation_v332 -v
```


## Exécution CI — environnement runtime

Le workflow V86 transmet au lanceur de saison le même `PYTHONPATH` que celui utilisé par la régression intégrée, y compris le dossier `runtime/` restauré depuis l'archive historique. Cette configuration est nécessaire pour résoudre les imports directs des modules historiques appelés par V91. La réussite de la simulation complète reste conditionnée au run GitHub Actions et à l'artefact de saison vérifié.
