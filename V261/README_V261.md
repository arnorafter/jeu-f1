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


## Addendum V275 — course interactive

Le lancement V261 prépare maintenant la grille avec V92 avant l'appel à V101. La session interactive reçoit donc le chrono neutre propre au GP puis le gain moteur/châssis V120 appliqué une seule fois, comme le parcours de championnat.


## Audit de raccordement chronométrique — 30 décembre 2026

Le lancement interactif actuel suit précisément cet ordre :
1. V117 (ou V257 si l'IA adverse est activée) construit le plan et les 18 voitures.
2. V92/V120 applique une seule fois le gain moteur + châssis au temps de base.
3. V314 peut ensuite ajouter une seule fois le delta pilote par tour, mais uniquement si le payload demande explicitement `driver_chronometry_enabled=true`.
4. V101 exécute la course.

Limites constatées :
- V314 utilise les expositions circuit V310, qui restent diagnostiques ; son application reste donc désactivée par défaut. La validation définitive des paramètres pilote V304 (note neutre 75 et coefficient total 0,009 s/point/événement) ne transforme pas, à elle seule, les expositions V310 en mesures certifiées.
- Le lancement interactif V261 ne passe pas actuellement par l'adaptateur V253 : les huit réglages choisis ne sont donc pas ajoutés par ce chemin live au plan V101. V253 sait appliquer un malus RACE dans le chemin V103/V91, à partir de huit valeurs explicites pour chaque pilote.
- Aucun raccordement de contribution d'affinité pilote-circuit n'est présent dans la séquence V261/V92/V314 contrôlée. V311 indique explicitement que l'affinité n'y est pas appliquée.

Ces éléments doivent rester distingués : le calcul d'une contribution, son activation dans le moteur, et la preuve de ses données d'entrée sont trois états différents. Aucun effet n'est activé implicitement par cet addendum.


## V316 — affinité pilote-circuit raccordée au moteur live

Après V92/V120, V261 applique automatiquement V316 à chacune des 18 voitures, avant le classement de départ et avant V101. La matrice issue des 324 associations validées du classeur V18 est contrôlée au chargement ; les alias calendrier Mexique→Mexico, Brésil→Brazil et Australie→Australia sont explicites, et l'ancien libellé « Défavorable » est normalisé en « Peu apprécié ».

Le delta par tour est ajouté directement au temps de base : très favorable −0,30 s ; favorable −0,15 s ; neutre 0 s ; peu apprécié +0,15 s ; très défavorable +0,30 s. Le rapport V316 est publié au lancement et dans les snapshots de course. Cette contribution est distincte de la chronométrie pilote V314 ; elle ne change aucun coefficient V304 et n'introduit aucune pondération globale.

Tests : matrice 324 couples, barème signé, application sur 18 voitures sans mutation de l'entrée et intégration V261 avant V101.


## V257 — prise en compte des fiches de réglages dans le lancement live

Dès que le payload contient `player_setups_by_gp`, V261 emprunte désormais le parcours V257 même si le commutateur IA adverse n'est pas activé. V257 vérifie les 54 fiches humaines, leurs 432 valeurs manuelles et les plages ingénieur finalisées, complète les 15 adversaires selon leurs propres décisions, puis V253 attache le malus RACE aux 18 voitures. Aucun des huit réglages du joueur n'est rempli automatiquement. Le résumé V257 est retourné au lancement de la course.

Sans fiches humaines, le parcours V117 direct reste inchangé. Le mode IA explicite continue également d'utiliser V257.


## Correction V316 — répartition sur la distance

Le delta de référence (±0,30 s ou ±0,15 s par tour) est converti en taux secondes/mètre en le divisant par la longueur du tour fournie par V115. V316 transmet ce taux aux voitures sans changer leur `base_lap_time_s`. V91 cumule le taux sur la distance du circuit à chaque tour et vérifie la cohérence de longueur (tolérance 2 m). Le cumul final du tour retrouve exactement le delta de référence. Les tours de formation sont exclus. L'effet est séparé de V314 et ne modifie aucun autre coefficient.


## V373 — incidents, abandons, pénalités et direction de course live

La session V261 utilise désormais le moteur physique versionné `V373/incident_enabled_race_engine_v373.py`, dérivé de la boucle V101 sans modifier le fichier historique V101.

- Génération d'incidents déterministe à seed identique à partir de l'usure, du risque moteur, de la pluie, du trafic, de la variabilité de rythme et de la compétence équipe.
- Perte de temps immédiate, dommages persistants sur plusieurs tours, abandon physique effectif et classement DNF/DSQ.
- Drapeau local, double jaune, Safety Car, drapeau rouge avec pause du tour et reprise sur grille.
- Compression des écarts sous Safety Car (35 % de l'écart précédent conservé par tour).
- Prolongation unique de trois tours verts si la reprise Safety Car intervient à moins de trois tours de la distance prévue ; aucune arrivée sous Safety Car.
- Avertissements, pénalités de temps, Drive-through, Stop & Go, échéance de trois tours verts et disqualification.
- Historique permanent des incidents, sanctions, services et décisions.
- La page `/race` expose le panneau Direction de course, les bandeaux temporaires, l'historique des incidents et des sanctions, et les statuts FINISHED / RETIRED / DISQUALIFIED.

Les seuils sont gelés et documentés dans `V373/REGLEMENT_SPORTIF_INCIDENTS_V373.md`. Il s'agit de paramètres de calibration du jeu, pas de fréquences statistiques prétendument réelles.

**Limite instrumentale restante :** la boucle live expose des temps au tour, pas une télémétrie latérale intra-tour. Un écart maximal de 0,65 s sert uniquement à repérer une lutte rapprochée ; il ne suffit pas à prouver un dépassement intérieur ou une faute d'espace. Aucune sanction de collision n'est donc attribuée sur ce seul écart. Le raccord de la règle d'espace en virage / zigzag au flux V157/V164 et à des fenêtres géométriques validées reste distinct de la direction de course incidents ci-dessus.

### Tests et CI V373

- `V373/test_incident_policy_v373.py` : taux, modificateurs, reproductibilité, neutralisations, compression et pénalités.
- `V261/test_live_race_session_v261.py` : intégration de session, DNF, drapeau rouge, reprise sur grille, extension Safety Car et compression réelle.
- `V111/test_f1_web_service_v111.py` : page HTTP et panneau client.
- Workflow : `.github/workflows/v373-incident-race-control.yml`.


## V453 — visibilité du contrôle quatre roues dans la session live

La session V261 publie désormais dans chaque snapshot le statut `NOT_ASSESSABLE_NO_SPATIAL_TELEMETRY` tant que le moteur V101 ne fournit pas de poses intra-tour horodatées. L'écran /race affiche ce statut dans le panneau Direction de course, avec la raison instrumentale et le runtime attendu (V167/V451).

Cette livraison ne prétend pas appliquer la règle des deux roues hors piste : V101 reste un moteur par tour et V161/V167 reste un flux de mouvement distinct, non couplé causalement au moteur live. Le statut restera bloquant jusqu'à la production de trajectoires latérales et de dimensions/géométrie explicites provenant du moteur de course effectivement utilisé.

Tests : assertion de présence du statut dans le snapshot source et vérification des éléments d'affichage dans V261/race.html. CI live V373 déclenchée sur les pushes de la branche V453.


## V465 — détection live d'un duel sur les 18 circuits

La session V261 initialise automatiquement le détecteur V465 à partir du
calendrier officiel de 18 GP. V465 réutilise les fenêtres V92 et les snapshots
longitudinaux V373/V158 pour publier un flash `OVERTAKE_OPPORTUNITY` dès qu'une
paire franchit la fenêtre dans l'écart temporel prévu.

Le signal indique uniquement la présence d'un duel : il ne décide pas du
succès/échec du dépassement et ne modifie aucun coefficient du calculateur
existant. Les événements sont dédupliqués par tour/fenêtre/paire. Le flash
informatif ne libère pas l'attente de décision du joueur.


## V466 — raccordement protégé de la télémétrie latérale

V261 tente maintenant de transmettre automatiquement les snapshots de progression au résolveur géométrique V464/V155 lorsqu'une télémétrie latérale explicite est présente. Le pont V466 exige un snapshot complet des 18 voitures et un offset latéral signé, fini et explicite pour chacune. En l'absence de cette donnée, il refuse le transfert sans inventer de position intérieure/extérieure et sans produire de résultat de dépassement.

**Limite actuelle :** le producteur natif V373 fournit toujours des segments longitudinaux sans `lateral_offset_m`. Le raccordement est prêt, mais le flux live natif ne peut pas encore déclencher la résolution latérale automatiquement. V465 reste un détecteur de présence ; V155/V462 restent le calculateur de résultat existant, inchangé.

Tests dédiés : `V466/test_explicit_lateral_handoff_v466.py` et régression V464. Rapport : `SUIVI/EXECUTIONS/V466-RACCORDEMENT-TELEMETRIE-LATERALE-2027-01-01.md`.
