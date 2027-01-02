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


## V458 — bandeaux de direction de course dans le Grand Prix en direct

L'écran V261 affiche maintenant un bandeau de direction de course distinct, accessible aux lecteurs d'écran (role alert et aria-live assertive) :
- **DRAPEAU ROUGE** : annoncé lorsqu'une Safety Car explicitement programmée tombe dans les trois derniers tours ; le message annonce une reprise de trois tours.
- **REPRISE — 3 TOURS** : affiché pendant chacun des trois tours supplémentaires, avec le numéro du tour de reprise.
- **SAFETY CAR DÉPLOYÉE** : affiché pour une neutralisation normale avant la fenêtre finale.

Le branchement V261 applique V455 à la liste explicite safety_car_laps de la configuration de course. Il ne crée aucun incident, ne déduit aucun déploiement depuis un écart chronométrique et ne prétend pas disposer d'une détection automatique d'accident. Une seconde Safety Car planifiée pendant les trois tours est ignorée par la règle et le bandeau l'indique. La simulation n'ajoute toujours pas de durée d'immobilisation chronométrée sous drapeau rouge.

Tests V261 : intégration de la politique V455, bannière accessible et compatibilité avec les tests de session live.

## V459 — nouveau départ arrêté manuel après drapeau rouge

Après le drapeau rouge de fin de course, V261 lance une procédure courte et jouable :
- compte à rebours fixe de 30 secondes pendant que les voitures se replacent sur la grille, dans l'ordre de course conservé au drapeau rouge ;
- allumage successif des cinq feux rouges ;
- bouton **PRENDRE LE DÉPART** utilisable par le joueur ; une pression avant extinction des feux est un faux départ ;
- après extinction, une réaction en une seconde ou moins est un bon départ ; au-delà, le départ est manqué ;
- un départ manqué ajoute 1,5 seconde au temps du joueur dans le moteur physique V101 ; un bon départ n'ajoute aucun temps ;
- la course reprend ensuite pour les trois tours déjà prévus. La deuxième Safety Car pendant cette séquence ne prolonge toujours pas la course.

Le compte à rebours et les feux sont visibles dans l'écran de course. Le bouton est désactivé pendant les 30 secondes et devient disponible avec la procédure des feux. Aucun temps réel de réparation ni attente externe n'est demandé.


## V459 — procédure courte de départ arrêté après drapeau rouge

- Le drapeau rouge déclenche une attente fixe de **30 secondes**, sans durée variable ni attente de 20 minutes.
- La grille et les cinq feux sont affichés dans l'écran de course.
- Le joueur appuie sur **PRENDRE LE DÉPART** après extinction des feux. Une réaction dans la seconde ne coûte rien ; un appui prématuré ou une réaction supérieure à une seconde entraîne une pénalité de 1,5 seconde.
- La course reprend pour les trois tours déjà décidés par V455/V457. Le délai de départ est ajouté au chrono du joueur dans V101, une seule fois ; il ne modifie aucun autre pilote ni coefficient sportif.
- Le démarrage manuel est accepté uniquement pendant la procédure des feux et une seule fois.
- Tests ajoutés : compte à rebours/départ manqué, faux départ, garde-fou de commande et présence du contrôle dans l'interface.
- La validation complète est confiée au workflow V457 sur cette branche ; aucun résultat CI n'est revendiqué tant que GitHub Actions ne l'a pas terminé.


## Correctif V460 — départ arrêté après drapeau rouge (2 janvier 2027)

Le départ manuel après drapeau rouge est désormais raccordé aux règles de départ déjà validées en V210/V211, sans créer de seuil ou de pénalité supplémentaire :

- délai de remise en grille de 30 secondes conservé ;
- pré-départ bleu de 5 secondes ;
- cinq feux rouges espacés d'une seconde ;
- extinction variable de 1 à 3 secondes après le cinquième feu, déterminée de façon reproductible via V210 ;
- toute pression avant extinction est un faux départ et applique uniquement la pénalité approuvée de 5 secondes ;
- après extinction, la réaction est classée par `classify_reaction_v210` (seuils 0,20 / 0,30 / 0,40 / 0,50 / 0,65 s) ; une réaction lente, y compris supérieure à 0,65 s, ne reçoit aucune pénalité de temps ;
- les cinq feux affichés dans l'interface suivent leur état réel, un par un.

Le correctif remplace les seuils et la pénalité inventés dans V459 (réaction supérieure à 1 seconde et ajout de 1,5 seconde). Les règles historiques V210/V211 ne sont pas modifiées. La validation automatisée du correctif reste soumise au workflow GitHub Actions de la branche.
