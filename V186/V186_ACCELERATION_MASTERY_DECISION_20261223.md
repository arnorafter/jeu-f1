# V186 — critère 6 : maîtrise de l'accélération

Date : 23 décembre 2026  
Branche : `v186-reconstructed-six-feature-engine`

## 1. Périmètre

Mesurer la qualité de commande de l'accélérateur : progressivité, stabilité et coordination de la remise des gaz. Cette caractéristique ne doit pas mesurer la vitesse atteinte, l'accélération longitudinale maximale, le temps parcouru ou la performance pure déjà traitée au critère 5.

Le critère 5 `acceleration_performance` est clôturé pour sa définition, son allocation Option A et son replay témoin. La présente étape ouvre donc le critère 6.

## 2. Données disponibles et premier audit réel

Le dépôt contient les séries car_data horodatées de 18 tours témoins (6 Bahreïn, 6 Silverstone, 6 Spa), fichier `V186/raw_braking_mastery_18_laps/raw_car_data_18_laps.json`. Le canal `throttle` est exploitable et nettement plus informatif que le canal `brake` : il contient des valeurs intermédiaires.

| Circuit | Tours | Échantillons throttle | ≤1 % | ≥95 % | Entre 1 et 95 % | Transitions ≥10 points |
|---|---:|---:|---:|---:|---:|---:|
| Bahreïn | 6 | 2 063 | 365 | 1 307 | 391 | 261 |
| Silverstone | 6 | 1 947 | 254 | 1 349 | 344 | 263 |
| Spa | 6 | 2 536 | 403 | 1 424 | 709 | 355 |

Les transitions sont comptées entre échantillons consécutifs lorsque l'intervalle temporel est positif et ≤0,75 s. Ce sont des volumes descriptifs, pas des erreurs de pilotage : les transitions normales de virage, les changements de rapport et les différences de tracé ne sont pas encore neutralisés.

## 3. Indicateurs candidats — sans validation à ce stade

1. **Progressivité de remise des gaz** : pente de throttle dans la phase de sortie, mesurée en points de pourcentage par seconde, avec durée de l'application et nombre de retours en arrière.
2. **Stabilité de la commande** : variations parasites et inversions de pente dans une fenêtre de remise des gaz, après lissage léger et en conservant les timestamps réels.
3. **Coordination throttle / frein** : chevauchement de pédales et transitions frein→accélérateur, uniquement comme indicateur contextuel ; ne pas assimiler automatiquement un chevauchement à une faute.
4. **Répétabilité spatiale** : comparer le même pilote sur le même virage et plusieurs tours, puis comparer les pilotes sur les mêmes portions et dans le même contexte de session.

Aucun indicateur ne doit récompenser simplement le fait d'accélérer plus tôt, d'atteindre 100 % plus vite ou d'avoir une accélération longitudinale plus forte : ces éléments relèvent du critère 5 et des conditions voiture/pneus.

## 4. Contrôles obligatoires avant score

- Synchroniser GPS et car_data sans extrapolation ; conserver les trous et timestamps irréguliers.
- Délimiter les fenêtres à partir des portions de piste, pas seulement des seuils throttle.
- Neutraliser autant que possible rapport engagé, vitesse d'entrée, courbure, freinage résiduel, DRS et conditions de session.
- Vérifier que les indicateurs ne sont pas dominés par le circuit, la voiture, les pneus ou le bruit de mesure.
- Tester la robustesse à plusieurs fenêtres de lissage raisonnables.
- Vérifier la séparation statistique entre pilotes au sein d'un même circuit et la répétabilité entre tours.
- Garder les 18 pilotes du jeu comme roster cible ; les pilotes OpenF1 2024 ne servent qu'à l'instrumentation.

## 5. Décision initiale

**CRITÈRE 6 OUVERT — audit du signal throttle effectué ; aucun score ni coefficient validé.**

Le signal throttle offre une base exploitable. Les simples comptages de transitions ne suffisent pas à noter la maîtrise. La prochaine étape est l'analyse des événements de remise des gaz sur portions GPS homologues, avec un journal par tour et une comparaison de robustesse des indicateurs.

Aucun coefficient V4, note pilote gelée, paramètre voiture, règle pneus/trafic ou règle sportive n'est modifié. Aucune conversion en secondes n'est proposée à ce stade.


## 6. Audit événementiel réel complémentaire — 18 tours

Rapport détaillé : `V186/V186_ACCELERATION_MASTERY_EVENT_AUDIT_20261223.md`.

Sonde exploratoire exécutée sur les séries GPS + car_data horodatées : 114 remises de gaz candidates (Bahreïn 33, Silverstone 40, Spa 41). Pentes médianes observées : 55,66 / 83,62 / 50,66 points throttle par seconde. Le GPS le plus proche dans le temps est à 0,228 s au maximum des bornes détectées.

Ce résultat établit la faisabilité d'une détection événementielle, mais pas la comparabilité des événements : les différences entre circuits sont trop fortes pour interpréter les pentes comme une note pilote. Les positions GPS n'ont pas encore été projetées sur la centerline dans cette sonde.

**Statut actualisé : méthode candidate et faisabilité établies ; critère non validé pour le scoring pilote.** Deux voies de clôture sont proposées dans le rapport d'audit : clôture technique provisoire sans note pilote, ou poursuite de la validation spatiale et statistique.

## 7. Poursuite de la validation complète — option B (23 décembre 2026)

### 7.1 Contrôle des références géométriques réellement disponibles

L'inventaire de la branche active a été repris avant toute projection spatiale :

- Le pipeline V186 de projection/synchronisation existe et sait effectuer l'alignement rigide, la projection segmentaire sur centerline, le déroulement curviligne et la synchronisation car_data sans extrapolation.
- La bibliothèque V141 de centerlines TUMFTM contient 12 circuits : Abu Dhabi, Australie, Autriche, Espagne, Brésil, Canada, Chine, Japon, Mexique, Zandvoort, COTA et Monza.
- Elle ne contient aucune centerline pour Bahreïn, Silverstone ou Spa, qui sont précisément les trois circuits du jeu de données événementiel du critère 6.
- Le pipeline d'audit V182 s'appuie sur le classeur géométrique Calcul_geometrie_portions_18_circuits_v1.xlsx. Ce classeur est référencé dans les manifestes, mais il n'est pas présent comme fichier exploitable dans l'arbre Git de la branche active. Le manifeste V174 décrit la source et son SHA-256, mais ne contient pas les coordonnées détaillées nécessaires à la projection.

### 7.2 Décision méthodologique

La projection spatiale demandée ne peut donc pas être exécutée de façon reproductible avec les références géométriques actuellement versionnées pour ces trois circuits. Il serait méthodologiquement incorrect de remplacer silencieusement les centerlines manquantes par une trajectoire d'un pilote témoin, puis de présenter les résultats comme une comparaison indépendante sur portions homologues : cela introduirait un biais de référence et ne garantirait pas une couverture complète des zones.

Les 18 tours sont des témoins OpenF1 2024, et non les 18 pilotes du jeu. Ils peuvent servir à valider l'instrumentation et la stabilité d'une méthode, mais pas à attribuer directement des notes aux 18 pilotes du jeu.

### 7.3 Résultat de cette étape

- Projection centerline sur les trois circuits : bloquée par absence des trois géométries de référence versionnées.
- Comparaison statistique de fenêtres homologues : non exécutée, car les bornes spatiales ne peuvent pas être garanties.
- Robustesse au lissage et répétabilité intra-pilote : non validables proprement tant que les mêmes fenêtres spatiales ne sont pas construites.
- Aucun score, classement ou temps gagné/perdu n'est produit.

### 7.4 Prochaine condition nécessaire

Récupérer et versionner les géométries détaillées de Bahreïn, Silverstone et Spa, avec leur provenance, leur longueur de référence et leurs contrôles de qualité. Ensuite seulement, reprendre le pipeline V186 sur les 18 tours : projection, synchronisation masquée à 0,75 s, détection des fenêtres homologues, neutralisation des facteurs contextuels, puis tests de robustesse et de répétabilité.

**Statut option B : validation complète engagée ; étape spatiale identifiée comme bloquée par une dépendance géométrique absente.** Cette réserve est factuelle et ne vaut ni validation ni rejet de la caractéristique. Aucun coefficient V4, aucune note pilote gelée et aucune règle pneus/trafic n'a été modifié.

## 8. Géométries récupérées et intégrées — option B

Les trois centerlines manquantes ont été récupérées depuis le dépôt public TUMFTM/racetrack-database, commit source e59595d1f3573b30d1ded6a08984935b957688e0, puis ajoutées à cette branche sous `V186/reference_centerlines_tumftm/` :

| Fichier | Points | Longueur fermée recalculée |
|---|---:|---:|
| Sakhir.csv (Bahreïn) | 1 082 | 5 405,7 m |
| Silverstone.csv | 1 178 | 5 886,8 m |
| Spa.csv | 1 401 | 7 000,1 m |

Les longueurs sont cohérentes avec les références V115 à l'arrondi affiché. Les fichiers contiennent également les largeurs droite/gauche de piste. Attribution : TUMFTM/racetrack-database ; centerlines originales issues d'OpenStreetMap ; licence LGPL-3.0. Les données TUMFTM précisent que les centerlines sont lissées et que leur qualité doit être contrôlée pour chaque circuit.

Un script d'analyse spatiale a été ajouté : `V186/analyze_acceleration_mastery_spatial_v186.py`. Il lit les 18 tours GPS/car_data déjà versionnés, aligne les trajectoires, projette les points sur les centerlines, synchronise les échantillons car_data avec un masque de continuité GPS de 0,75 s, puis calcule des diagnostics événementiels (progressivité, inversions de commande, variabilité throttle, changements de rapport, DRS et frein résiduel). Un workflow GitHub Actions dédié est également versionné.

### État d'exécution

Les déclenchements Actions ont échoué avant la création du runner (jobs terminés en échec avec `runner_id=0` et sans étapes exécutées). Aucun artefact d'analyse n'a donc été produit ; il serait faux de présenter des métriques spatiales calculées comme résultats.

### Prochaine opération technique

Relancer le workflow lorsque l'exécution GitHub Actions est disponible, contrôler les 18 projections (couverture, erreur transversale, sens et continuité), puis examiner les événements comparables. Les événements ne seront agrégés en score que si les fenêtres sont homologues et si les indicateurs résistent aux tests de lissage et aux facteurs contextuels.

**Statut : dépendance géométrique résolue et versionnée ; exécution statistique en attente de runner GitHub Actions.** Aucun score pilote ni conversion en secondes n'a été calculé. Aucun coefficient V4, note gelée ou mécanisme pneus/trafic n'a été modifié.

## Correctif du 23 décembre 2026 — appel de projection spatiale

La revue statique du script `analyze_acceleration_mastery_spatial_v186.py` a révélé un défaut bloquant avant calcul : `align()` renvoie le score d'ajustement et les coordonnées GPS alignées, mais l'appelant transmettait le score scalaire à `project()` au lieu des coordonnées. Le point d'entrée a été corrigé pour projeter les coordonnées alignées et conserver le score d'ajustement dans les diagnostics (`alignment_fit_score_m`).

Commit : `e665f62feecb8e753c4a08a5db6a297c55e25b8b`.

Ce correctif est une correction de code issue de revue statique. Il n'est pas encore validé par exécution : les runs GitHub Actions précédents échouent avant attribution d'un runner (runner_id=0, aucune étape exécutée). Aucun résultat spatial, score pilote ou conversion en secondes n'est donc revendiqué.


## 9. Audit temporel indépendant exécuté sans GitHub Actions — 23/12/2026

Un replay temporel indépendant des 18 tours témoins a été exécuté dans l'environnement disponible, sans service payant ni runner GitHub Actions. Il vérifie la continuité GPS ≤0,75 s et compare la détection des remises de gaz avec des médianes glissantes de largeur 1, 3 et 5.

Résultats : 91, 91 et 90 événements candidats respectivement. Couverture car_data valide minimale : 97,67 %. La stabilité du total est encourageante mais la répartition par tour varie avec le lissage ; l'identité et la localisation des événements ne sont donc pas encore validées.

Rapport détaillé : `V186/V186_ACCELERATION_MASTERY_TEMPORAL_ROBUSTNESS_20261223.md`.

**Décision inchangée :** signal temporel exploitable et audit de robustesse réalisé ; pas de score pilote, classement ou conversion en secondes. Le calcul spatial centerline n'a pas été exécuté et reste à vérifier. Aucun paramètre gelé ni coefficient V4 modifié.


## 10. Revue statique du calcul spatial — 23 décembre 2026

Une revue ciblée du script spatial a identifié un défaut dans le comptage des répétitions spatiales : la distance circulaire pouvait devenir négative lorsque l'écart de coordonnées dépassait une longueur de tour, et le compteur comptait des événements plutôt que des tours distincts. Le script a été corrigé pour normaliser l'écart modulo la longueur du circuit, appliquer la distance circulaire minimale et compter les tours témoins distincts dans le voisinage de 100 m.

Commit du correctif : `435fe1a28326ea9a76e7ca499f7f60dedb555bcd`.

Ce correctif est une revue/correction statique. Le script spatial complet n'a toujours pas été exécuté ; aucune métrique géométrique, répétabilité spatiale ou mesure pilote nouvelle n'est donc revendiquée. Le voisinage de 100 m reste exploratoire et ne définit pas à lui seul l'identité d'un virage.


## 11. Correction de la fenêtre de remise des gaz — revue statique

Une seconde anomalie a été identifiée dans le détecteur d'événements : la boucle de recherche imposait une progression du throttle sans baisse supérieure à 1 point avant d'atteindre 95 %. Or le diagnostic calculait ensuite les inversions de commande (baisses supérieures à 2 points) sur cette même fenêtre. Cette condition rendait donc le diagnostic d'inversions artificiellement nul ou presque par construction.

Correction enregistrée au commit `288e749f28c109445b184fed1940424cc5f6dcd1` : la fenêtre est désormais suivie jusqu'au premier échantillon à 95 % sans imposer de monotonie ; les inversions peuvent être mesurées réellement. L'événement est également rejeté si le frein est actif à n'importe quel échantillon de la fenêtre, au lieu du test précédent qui vérifiait seulement qu'au moins un échantillon était à zéro.

Il s'agit d'une correction statique du code, non d'une validation par exécution. Les comptages précédents (y compris les 90–91 événements de l'audit temporel) ne sont pas recalculés par cette correction et ne doivent pas être présentés comme résultats du détecteur spatial corrigé.


## 12. Replay spatial indépendant — 23 décembre 2026

Un replay indépendant en JavaScript a été exécuté directement sur les 18 tours témoins et les trois centerlines, sans GitHub Actions, Render ni service payant. Le résultat brut est archivé dans `V186/acceleration_mastery_spatial_diagnostic_independent_js_20261223.json` (commit `81bfc30a261c0e30446627caa797d29d4eaf5712`). Il s'agit d'une réimplémentation exploratoire de l'alignement/projection, pas de l'exécution du script Python SciPy de référence.

Le détecteur a produit 98 événements candidats (Bahreïn 37, Silverstone 28, Spa 33), avec couverture car_data valide de 97,67 % à 98,45 %. Mais le contrôle géométrique échoue : RMSE de projection maximal par circuit de 18,74 m à 20,53 m et P95 jusqu'à 32,02 m. Ces erreurs sont trop élevées pour identifier des portions homologues ou comparer les pilotes. Le diagnostic d'inversions médian est nul sur les trois circuits ; il doit être traité comme un signal d'alerte, pas comme une preuve de qualité.

**Conclusion : le calcul a enfin été exécuté indépendamment, mais le critère 6 n'est pas validable.** Les 98 événements ne sont ni un score ni une mesure pilote. La couverture temporelle élevée ne compense pas une projection géométrique imprécise. Le JSON est conservé comme diagnostic d'échec de QA, sans modifier les coefficients V4 ni les notes gelées.
