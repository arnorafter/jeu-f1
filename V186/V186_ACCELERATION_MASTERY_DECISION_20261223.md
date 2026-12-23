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
