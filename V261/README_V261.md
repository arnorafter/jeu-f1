# V261 — véritable session de Grand Prix interactive

## Ce qui est raccordé

- Écran dédié accessible à `/race`, également lié depuis le tableau de bord.
- Import du fichier JSON complet de nouvelle partie (18 pilotes et 18 GP), choix du Grand Prix et du pilote humain.
- Démarrage d'une simulation d'un seul GP avec les 18 voitures du plan validé V117, ou les plans enrichis par les cinq IA via V257 si l'option IA est activée.
- La simulation tourne dans un worker serveur et utilise le moteur physique réel V101.
- Publication à chaque fin de tour des 18 positions, écarts, temps du dernier tour, composé, usure, carburant et données physiques disponibles.
- Le moteur avance automatiquement après une courte fenêtre de commande ; il ne demande pas une validation obligatoire à chaque tour.
- Le joueur peut régler le mode moteur et choisir le composé au prochain arrêt ; le choix de composé remplace celui du prochain arrêt prévu ou programme un arrêt au tour choisi.
- Un bouton « Valider et continuer » réveille explicitement la boucle du moteur pendant la fenêtre de commande ; les commandes déjà préparées sont appliquées au tour ciblé. Sans clic, le délai de sécurité existant conserve la reprise automatique.
- Radio ingénieur à la demande : concurrents, météo observée, pneus, stratégie et arrêts. Les réponses sont tirées des données observées, sans météo future ni optimum caché.
- Un seul GP actif par processus serveur. Une nouvelle session concurrente est refusée.

## API

- `GET /race` : écran de course.
- `POST /api/race/session` : démarre une course à partir du brouillon complet fourni.
- `GET /api/race/session/{session_id}` : état et classement courant.
- `POST /api/race/session/{session_id}/command` : commande moteur, choix de pneu ou reprise explicite (`continue: true`).
- `POST /api/race/session/{session_id}/engineer` : question à l'ingénieur.

## Limites à ne pas masquer

- Les sessions sont conservées en mémoire du processus : un redémarrage du serveur interrompt la course ; il n'y a pas encore de reprise après redémarrage ni de stockage multi-utilisateur.
- La simulation V101 actuelle est sèche. Les pneus intermédiaires/pluie et leur température ne sont pas activés.
- Les flashs sont limités aux faits confirmés disponibles dans les données de fin de tour. Il n'y a pas encore de détection géométrique des occasions de dépassement ou des défenses.
- Les commandes STOP au repère du box et RELEASE au signal du mécanicien, l'animation de service aux stands et les caméras immersives/TV ne sont pas encore raccordées à la physique du pit stop.
- Le moteur V101 accepte les commandes entre tours, mais le tour complet se calcule dans le worker serveur ; cette version ne simule pas encore l'animation graphique continue de la voiture sur le circuit.

## Tests

`python -m pytest -q V260/test_live_lap_control_v260.py V261/test_live_race_session_v261.py V111/test_f1_web_service_v111.py`


## V263 — cohérence du télémètre carburant en course live

Le snapshot de la session sélectionne désormais l'enregistrement physique du pilote correspondant exactement au dernier tour terminé. Avant ce correctif, il conservait le premier enregistrement de la course : le carburant affiché dans le panneau physique et l'état Safety Car pouvaient donc être périmés alors que le classement avait avancé.

Un test de session réelle vérifie au tour 3 que la télémétrie affichée correspond au tour 2, que l'état Safety Car est celui réellement appliqué et que le carburant après le tour correspond au carburant restant du classement.

Aucune consommation, aucun coefficient, aucune règle de carburant ou règle sportive n'est modifié.

Test : `python -m pytest -q V261/test_live_race_session_v261.py`.


### Précision de la télémétrie carburant

Le registre physique conserve le carburant avec sa précision de calcul ; le classement publicise le carburant arrondi au centième de kilogramme. Les tests comparent donc ces deux représentations à 0,01 kg, sans modifier la consommation ni les valeurs physiques.


### Garde-fou de reprise explicite — 27 décembre 2026

- La commande API `continue` est maintenant acceptée uniquement avec la valeur booléenne `true` et pendant une véritable fenêtre de décision du joueur. Les appels prématurés et les valeurs `false` sont rejetés, au lieu de produire une reprise silencieusement perdue.
- Le test de session attend une fenêtre réelle, vérifie le rejet des deux cas invalides, déclenche la reprise, puis confirme que le tour avance. Il libère toujours le slot serveur dans un bloc `finally`.
- Ceci ne prétend pas simuler l'animation STOP/RELEASE physique : le moteur V101 ne fournit toujours pas les événements/étapes d'animation nécessaires.


## Garde-fou pilote de la session live V261 — 28 décembre 2026

Lorsque le mode cinq écuries IA est activé, la session de Grand Prix vérifie maintenant que le pilote choisi appartient bien à l'écurie déclarée comme écurie du joueur. Le moteur pouvait auparavant démarrer une course en prenant un pilote rival comme pilote humain, alors que V257 avait préparé les réglages et l'IA autour de l'écurie choisie. Le contrôle est effectué avant l'allocation d'une session/du worker. Test de régression ajouté avec un payload IA complet et les 18 manches ; aucune règle sportive, aucun coefficient, aucune donnée pilote ou stratégie n'est modifié.
