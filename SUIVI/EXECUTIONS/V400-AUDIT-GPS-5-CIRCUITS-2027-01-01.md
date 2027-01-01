# V400 — Reprise complète des cinq circuits bloqués — 1 janvier 2027

## Résultat

Les cinq circuits disposent maintenant d'une preuve de cohérence GPS sur six tours secs de six pilotes distincts. Pour quatre circuits, les positions ont été récupérées directement via l'API F1Archive et comparées à la géométrie TUMFTM épinglée. Imola a été vérifié avec l'archive télémétrique locale 2024.

**Un circuit supplémentaire, Hockenheim, passe maintenant le contrôle strict de géométrie TUMFTM et de longueur.** Nürburgring reste conditionnel. Abu Dhabi et Zandvoort restent rejetés comme géométries TUMFTM actuelles à cause de leur écart de longueur. Imola reste bloqué par l'absence de largeurs gauche/droite.

## Tableau des cinq circuits

| Circuit | Six tours GPS | Alignement inter-tours max RMSE | Centreline TUMFTM | Écart longueur GPS/TUMFTM | Décision géométrie |
|---|---|---:|---|---:|---|
| Abu Dhabi | Oui, 2024 qualifying | 6,014 m | 1 110 pts, largeurs présentes, RMSE max 9,472 m | -5,683 % | Rejet — longueur/layout |
| Imola | Oui, 2024 qualifying local | 7,081 m | Pas de centreline TUMFTM exploitable ni de largeur | -0,981 % vs V115 | Centreline GPS cohérente, largeurs manquantes |
| Zandvoort | Oui, 2024 qualifying | 5,818 m | 864 pts, largeurs présentes, RMSE max 4,285 m | -2,441 % | Rejet — longueur/layout |
| Hockenheim | Oui, 2019 qualifying | 6,386 m | 914 pts, largeurs présentes, RMSE max 2,567 m | -0,082 % | **Pass géométrique** |
| Nürburgring | Oui, 2020 qualifying | 4,197 m | 1 029 pts, largeurs présentes, RMSE max 5,505 m | -1,141 % | Conditionnel — réconciliation de longueur |

Les alignements inter-tours des quatre audits API ont une couverture minimale comprise entre 98,682 % et 99,325 % et une cohérence directionnelle minimale de 99,843 % (Abu Dhabi) à 100 % (les trois autres). Les chiffres de couverture du tableau source TUMFTM sont évalués séparément des comparaisons inter-tours.

## Détail et décisions

### Abu Dhabi
- F1Archive 2024 qualifying, six tours secs : NOR 4/15, PIA 81/15, SAI 55/15, HUL 27/16, VER 1/11, GAS 10/17.
- Référence GPS 5 231,371 m ; cohérence inter-tours max RMSE 6,014 m, couverture min. 99,067 %, direction min. 99,843 %.
- TUMFTM (1 110 points, largeurs présentes) donne une longueur de 5 546,570 m, soit -5,683 % par rapport à la référence GPS. Son RMSE maximal reste juste sous 10 m (9,472 m), mais l'écart de longueur dépasse le seuil de rejet de 2 %.
- Décision : la télémétrie 2024 est cohérente ; le TUMFTM actuel ne correspond pas au layout/à la référence de longueur du jeu. Ne pas transférer ses largeurs sur la ligne GPS avant réconciliation du layout.

### Imola
- Archive locale 2024 qualifying : VER 17, PIA 14, NOR 18, LEC 20, SAI 19, RUS 17 ; six tours secs.
- RMSE inter-tours max 7,081 m, couverture min. 98,294 %, direction 100 %. Longueur de référence GPS 4 850,106 m contre 4 898,161 m V115 (-0,981 %).
- Le centreline GPS dense est techniquement reconstructible. La géométrie alternative antérieure n'a que 84 points et aucune largeur vérifiée. Aucune source de largeur gauche/droite suffisamment fiable n'a été acceptée.
- Décision : centreline cohérente, mais circuit non chargeable pour les duels tant que les limites/largeurs ne sont pas établies.

### Zandvoort
- F1Archive 2024 qualifying : six tours secs, dont NOR 4/13, VER 1/13, PIA 81/15, RUS 63/17, PER 11/16, LEC 16/23.
- Référence GPS 4 211,104 m ; RMSE inter-tours max 5,818 m, couverture min. 98,682 %, direction 100 %.
- TUMFTM (864 points, largeurs présentes) : RMSE max 4,285 m, couverture min. 98,958 %, direction 99,814 %, mais longueur 4 316,484 m, soit -2,441 % vs GPS.
- Décision : très bonne concordance spatiale locale, mais écart de longueur supérieur à 2 %. Garder rejeté jusqu'à la réconciliation de la ligne et du layout.

### Hockenheim
- F1Archive 2019 German GP qualifying : six tours retenus sur sept candidats examinés.
- Référence GPS 4 565,444 m ; RMSE inter-tours max 6,386 m, couverture min. 98,881 %, direction 100 %.
- TUMFTM (914 points et profil de largeurs) : RMSE max 2,567 m, couverture min. 99,015 %, direction 100 %, longueur 4 569,202 m, soit -0,082 % vs GPS.
- Un candidat (pilote 16, tour 2) a été exclu de façon transparente : couverture TUMFTM 94,639 %, sous le seuil 95 %. Le candidat suivant (pilote 55, tour 11) l'a remplacé ; six pilotes distincts passent alors le gate.
- Décision : **premier des cinq circuits à passer le gate géométrique TUMFTM + longueur**. Cela ne vaut pas encore validation de duel ni promotion production.

### Nürburgring
- F1Archive 2020 Eifel GP qualifying : six tours secs, référence BOT 77/18.
- Référence GPS 5 085,390 m ; RMSE inter-tours max 4,197 m, couverture min. 99,325 %, direction 100 %.
- TUMFTM (1 029 points et largeurs) : RMSE max 5,505 m, couverture min. 99,223 %, direction 100 %, longueur 5 144,105 m, soit -1,141 % vs GPS.
- Décision : conditionnel selon le seuil V182 (écart longueur entre 1 % et 2 %). Réconcilier la longueur/référence avant promotion.

## Méthode et garde-fous

- V399 interroge l'API F1Archive en lecture seule ; sélectionne les tours valides, non supprimés, non pit-in/out, secteurs complets et météo sèche sur la fenêtre du tour.
- Jusqu'à dix pilotes distincts peuvent être examinés. Les six tours les plus rapides qui passent le gate géométrique sont retenus ; tout candidat écarté et son motif restent dans les métriques.
- ICP rigide 2D : 8 orientations initiales, 25 itérations, fit tronqué 85 %, métriques sur les points disponibles.
- Seuils : RMSE < 10 m, couverture >=95 %, cohérence directionnelle >=95 %. Longueur : <=1 % pass, >1 % et <=2 % conditionnel, >2 % rejet.
- Aucune télémétrie brute ni coordonnées GPS dérivées F1Archive ne sont conservées dans GitHub. Seuls les agrégats, références et métriques sont enregistrés ; l'artefact de CI métriques est conservé 7 jours.
- La présence d'un profil de largeur TUMFTM ne prouve pas à elle seule que les largeurs peuvent être transférées à une autre ligne GPS : orientation, stationnement, côtés gauche/droite et limites doivent être audités explicitement.

## Prochaine étape technique

1. Hockenheim : intégrer son centreline TUMFTM validé dans le chargeur fail-closed, puis faire le test V393/V395 sur duels à deux voitures, virages et limites.
2. Nürburgring : réconcilier le delta de longueur de 1,141 %, puis même validation de duels.
3. Zandvoort et Abu Dhabi : trouver un tracé source de la bonne version/layout ou justifier une nouvelle géométrie GPS avec des largeurs dont la provenance est autorisée.
4. Imola : trouver une source de largeurs gauche/droite vérifiables ; ne pas inventer les limites à partir de la seule trajectoire.
5. Après cela seulement, raccorder les géométries au moteur de course actif et tester les duels continus entre échantillons.

Aucun règlement, coefficient sportif, pénalité ou Safety Car modifié. Aucun circuit bloqué n'est encore déclaré production-ready. PR #243 reste en brouillon ; aucun merge ni déploiement.
