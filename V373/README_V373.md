# V373 — moteur d'incidents et direction de course

V373 ajoute une couche de décision et une boucle physique incident-aware à la course interactive V261.

## Fichiers
- `incident_policy_v373.py` : taux, modificateurs, gravité, pertes de temps, dommages, responsabilité, drapeaux, sanctions et compression Safety Car.
- `incident_enabled_race_engine_v373.py` : fork versionné de la boucle V101 qui applique les effets en course, retire réellement les voitures DNF/DSQ, gère les drapeaux rouges et la distance dynamique.
- `test_incident_policy_v373.py` : tests de règles et seuils.
- `REGLEMENT_SPORTIF_INCIDENTS_V373.md` : règlement chiffré et limites.
- `../V261/live_race_session_v261.py` : raccordement de session, pénalités, historique et diffusion UI.
- `../V261/race.html` : bandeaux et panneau de Direction de course.
- `../.github/workflows/v373-incident-race-control.yml` : CI de bout en bout.

## Contrats de fonctionnement
1. Le générateur est déterministe pour un même seed, tour et état observé.
2. Les données consommées sont celles du tour précédent ; aucun état futur n'est lu.
3. Le moteur reçoit les incidents du tour courant avant le calcul physique du tour.
4. Les pertes de temps, dommages, DNF et DSQ sont appliqués dans la boucle physique, pas seulement ajoutés au texte de l'interface.
5. Les voitures DNF/DSQ ne sont plus intégrées aux tours physiques suivants.
6. La Safety Car neutralise la physique et compresse le peloton ; le tour final est retenu tant qu'elle est active.
7. Le drapeau rouge ne consomme pas un tour de course ; le même tour reprend sur la grille.
8. Les pénalités et décisions sont conservées dans des historiques append-only de session.

## Exécution locale
Depuis la racine du dépôt, après restauration des modules historiques de l'archive runtime :

```bash
PYTHONPATH=V373 python -m unittest discover -s V373 -p 'test_*.py' -v
```

La CI restaure le runtime historique et exécute aussi les tests V261 et V111.

## Limite de télémétrie
Le moteur live actuel est basé sur des tours chronométrés et n'expose pas les positions latérales à chaque point de freinage/apex. Les contacts utilisent donc une fenêtre d'écart de 0,65 s uniquement pour repérer les luttes rapprochées. Sans preuve géométrique intra-tour, une collision reste un incident de course sauf faute causale explicitement générée. Les sanctions pour zigzag, changement de trajectoire au freinage et espace intérieur/extérieur ne sont pas inventées à partir de cette seule fenêtre.

## Progression intra-tour segmentée (nouveau)

Le moteur peut maintenant recevoir un callback optionnel `progress_snapshot_sink`.
Pendant la course, il émet à chaque tour une suite de snapshots horodatés à pas de 0,5 s,
avec les voitures présentes à cet instant et leur progression longitudinale
normalisée sur leur tour. La provenance est **SIMULATION_GENERATED** : la
vitesse est une moyenne de tour et les offsets latéraux ne sont pas mesurés.
V261 collecte et expose ces snapshots dans la session live. Ce flux permet de tester le transport synchronisé V158/V157/V155 sans déduire
un dépassement du classement ou d'un écart de chronométrage. Il ne constitue
pas encore une télémétrie latérale de course ni un raccordement automatique
V261→V464 : les fenêtres de dépassement homologuées par circuit restent à
fournir avant de publier des décisions de duel en direct.
